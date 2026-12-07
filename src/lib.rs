use oxc_parser::ParseOptions;
use oxc::span::SourceType;
use pyo3::{create_exception, exceptions::PyException, prelude::*, types::{PyDict, PyTuple}};

#[derive(thiserror::Error, Debug)]

pub enum OxcErr {
    #[error("UnknownExtension: {0}")]
    UnknownExtension(#[from] oxc::span::UnknownExtension),
    #[error("{0}")]
    FatalError(String),
}

create_exception!(pyoxc, OxcError, PyException);

impl From<OxcErr> for PyErr {
    fn from(value: OxcErr) -> Self {
        OxcError::new_err(value.to_string())
    }
}
/// Used for handpicking OXC SourceTypes
/// Each one is derrived from a function from SourceType
/// SEE: https://docs.rs/oxc_span/latest/oxc_span/struct.SourceType.html#method.mjs
/// This method was chosen to limit the costliness of the setup.
#[derive(PartialEq, Eq, Clone, Copy)]
#[pyclass(eq, eq_int, name = "SourceType", from_py_object)]
pub enum PySourceType {
    Mjs = 0,
    Cjs = 1,
    Script = 2,
    Unambiguous = 3,
    Jsx = 4,
    Ts = 5,
    Tsx = 6,
    Dts = 7,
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
    options: ParseOptions,
    source_type: SourceType,
    py_source_type: PySourceType,
}

impl Default for PyParser {
    fn default() -> Self {
        Self {
            options: ParseOptions::default(),
            source_type: SourceType::default(),
            py_source_type: PySourceType::Mjs,
        }
    }
}

impl PyParser {
    pub fn rs_set_source_type(&mut self, source_type: PySourceType) {
        self.source_type = source_type.into();
        self.py_source_type = source_type.clone();
    }

    pub fn rs_parse(
        &mut self,
        source_text: &str,
        include_ts_fields: bool,
        ranges: bool,
    ) -> Result<String, OxcErr> {
        let alloc = oxc_allocator::Allocator::new();
        let parser = oxc_parser::Parser::new(&alloc, &source_text, self.source_type);
        let ret = parser.with_options(self.options).parse();
        if ret.fatal_error {
            // TODO: Better error message when figured out or when a PR fixes it.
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
    fn __new__(
        _args: &Bound<'_, PyTuple>,
        _kwargs: Option<&Bound<'_, PyDict>>,
    ) -> PyResult<Self> {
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
/// A Python module implemented in Rust.
#[pymodule]
mod pyoxc {
    use pyo3::prelude::*;

    #[pymodule_export]
    use super::OxcError;
    #[pymodule_export]
    use super::PyParser;
    #[pymodule_export]
    use super::PySourceType;
}
