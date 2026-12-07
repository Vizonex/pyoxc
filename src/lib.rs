use oxc::span::SourceType;
use pyo3::sync::MutexExt;
use pyo3::{
    create_exception,
    exceptions::PyException,
    prelude::*,
    types::{PyDict, PyTuple},
};
use std::sync::{Mutex, MutexGuard};
use std::{
    marker::{Send, Sync},
    sync::PoisonError,
};

#[derive(thiserror::Error, Debug)]

pub enum OxcErr {
    #[error("Unknown Extension Error: {0}")]
    UnknownExtension(#[from] oxc::span::UnknownExtension),
    #[error("Fatal Error: {0}")]
    FatalError(String),
    #[error("Posioned Lock Error: {0}")]
    PoisonError(String),
}

create_exception!(pyoxc, OxcError, PyException);

impl From<OxcErr> for PyErr {
    fn from(value: OxcErr) -> Self {
        OxcError::new_err(value.to_string())
    }
}

impl<T> From<PoisonError<T>> for OxcErr {
    fn from(value: PoisonError<T>) -> Self {
        Self::PoisonError(value.to_string())
    }
}

/* Forked from another dead project of mine.
    https://github.com/Vizonex/pyrv8/blob/main/src/locking.rs
*/

/** Enables unsyncable types to be resynced to PyO3.
 *
 * If anybody wants my GIL object as a mini Crate Throw an issue - Vizonex
*/
pub struct GIL<T>(Mutex<T>);

impl<T> GIL<T> {
    /** Creates a new mutex */
    pub fn new(t: T) -> Self {
        Self(Mutex::new(t))
    }
    /** Obtains object from the given mutex */
    pub fn get(&self) -> Result<MutexGuard<'_, T>, PoisonError<MutexGuard<'_, T>>> {
        Python::attach(|py| match self.0.lock_py_attached(py) {
            Ok(r) => Ok(r),
            Err(e) => Err(e),
        })
    }
}

impl<T: std::default::Default> Default for GIL<T> {
    /** Builds mutex from default trait along with the item inside. */
    fn default() -> Self {
        Self::new(T::default())
    }
}

unsafe impl<T> Sync for GIL<T> {}
unsafe impl<T> Send for GIL<T> {}

/// Used for handpicking OXC SourceTypes
/// Each one is derrived from a function from SourceType
/// SEE: https://docs.rs/oxc_span/latest/oxc_span/struct.SourceType.html#method.mjs
/// This method was chosen to limit the costliness of the setup.
#[derive(PartialEq, Eq, Clone, Copy)]
#[pyclass(eq, eq_int, name = "SourceType", from_py_object)]
pub enum PySourceType {
    Cjs = 0,
    Dts = 1,
    Jsx = 2,
    Mjs = 3,
    Script = 4,
    Ts = 5,
    Tsx = 6,
    Unambiguous = 7,
}

impl Default for PySourceType {
    fn default() -> Self {
        Self::Mjs
    }
}

impl From<PySourceType> for SourceType {
    fn from(value: PySourceType) -> Self {
        match value {
            PySourceType::Cjs => SourceType::cjs(),
            PySourceType::Dts => SourceType::d_ts(),
            PySourceType::Jsx => SourceType::jsx(),
            PySourceType::Mjs => SourceType::mjs(),
            PySourceType::Script => SourceType::script(),
            PySourceType::Ts => SourceType::ts(),
            PySourceType::Tsx => SourceType::tsx(),
            PySourceType::Unambiguous => SourceType::unambiguous(),
        }
    }
}

// XXX: Until we figure out how to correctly carry (oxc::allocator::Allocator)
// it will have to made on each run.
#[pyclass(name = "Parser", subclass)]
pub struct PyParser {
    options: oxc::parser::ParseOptions,
    source_type: SourceType,
    py_source_type: PySourceType,
    allocator: GIL<oxc::allocator::Allocator>,
}

impl Default for PyParser {
    fn default() -> Self {
        Self {
            options: oxc::parser::ParseOptions::default(),
            source_type: SourceType::default(),
            py_source_type: PySourceType::Mjs,
            allocator: GIL::default(),
        }
    }
}

impl PyParser {
    pub fn rs_set_source_type(&mut self, source_type: PySourceType) {
        self.source_type = source_type.into();
        self.py_source_type = source_type.clone();
    }

    /** External layer for parsing javascript & typescript code */
    pub fn rs_parse(
        &mut self,
        source_text: &str,
        include_ts_fields: bool,
        ranges: bool,
    ) -> Result<String, OxcErr> {
        let alloc = self.allocator.get()?;
        let ret = oxc::parser::Parser::new(&alloc, &source_text, self.source_type)
            .with_options(self.options)
            .parse();
        if ret.fatal_error {
            // TODO: Better diagnosis message when figured out or when a PR comes along to fix it.
            return Err(OxcErr::FatalError(
                "Unable to parse provided source text".to_string(),
            ));
        }
        return Ok(ret.program.to_estree_json(include_ts_fields, ranges));
    }
}

#[pymethods]
impl PyParser {
    #[new]
    #[pyo3(signature = (*_args, **_kwargs))]
    fn __new__(_args: &Bound<'_, PyTuple>, _kwargs: Option<&Bound<'_, PyDict>>) -> PyResult<Self> {
        Ok(Self::default())
    }
    #[pyo3(signature = (
            parse_regular_expression=false,
            allow_return_outside_function=false,
            preserve_parens=true,
            allow_v8_intrinsics=false,
            enable_ident_hashes=true,
            source_type = PySourceType::Mjs
        ))]
    pub fn __init__(
        &mut self,
        parse_regular_expression: bool,
        allow_return_outside_function: bool,
        preserve_parens: bool,
        allow_v8_intrinsics: bool,
        enable_ident_hashes: bool,
        source_type: PySourceType,
    ) -> PyResult<()> {
        self.options.parse_regular_expression = parse_regular_expression;
        self.options.allow_return_outside_function = allow_return_outside_function;
        self.options.preserve_parens = preserve_parens;
        self.options.allow_v8_intrinsics = allow_v8_intrinsics;
        self.options.enable_ident_hashes = enable_ident_hashes;
        self.rs_set_source_type(source_type);
        Ok(())
    }

    #[getter]
    pub fn source_type(&self) -> PySourceType {
        self.py_source_type
    }

    #[setter]
    pub fn set_source_type(&mut self, source_type: PySourceType) -> PyResult<()> {
        self.rs_set_source_type(source_type);
        Ok(())
    }

    /// Parses javascript
    /// There is no direct parse function
    /// (which is handled via python to create a msgspec estree)
    #[pyo3(signature = (
            source_text,
            include_ts_fields = false,
            ranges = false
        ))]
    pub fn parse_to_json(
        &mut self,
        source_text: String,
        include_ts_fields: bool,
        ranges: bool,
    ) -> PyResult<String> {
        Ok(self.rs_parse(&source_text, include_ts_fields, ranges)?)
    }
}

/// A Small Javascript Parser Module written in Rust
#[pymodule]
mod pyoxc {
    #[pymodule_export]
    use super::OxcError;
    #[pymodule_export]
    use super::PyParser;
    #[pymodule_export]
    use super::PySourceType;
}
