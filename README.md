# PyOxc
A Small but useful javascript parser inspired by [meryiah](https://github.com/meriyah/meriyah) 
with better performance than SWC and a [msgspec](https://github.com/msgspec/msgpec) layer for 
interacting with estrees.

# Installation
```
pip install pyoxc
```

```
uv pip install pyoxc
```

# Usage

```python
from pyoxc import Parser

if __name__ == "__main__":
    parser = Parser()
    data = parser.parse("1 + 2", ranges=True, include_ts_fields=True)
    # Program(
    #   sourceType='module', 
    #   body=[ExpressionStatement...], ...)
    print(data)

    json_data = parser.parse_to_json("1 + 2")
    # {"type":"Program","body":[{"type":"ExpressionStatement", ...]
    print(json_data)
```

## Features
- It is possible to recreate [yt-dlp-ejs](https://github.com/yt-dlp/ejs) things in python if you really wanted to.

- This also enables the ability of webscraping HTML5 javascript allowing for the most annoying to puzzles to be solved.

## Alternatives
if you need a full blown javascript runner instead that is tiny 
and efficient I highly recommend my other project [CYJS](https://github.com/Vizonex/CYJS) 
which handles most and is based off pyduktape with a friendlier code license.


