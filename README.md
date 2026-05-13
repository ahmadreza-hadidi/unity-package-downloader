# Unity Package Downloader

[![Python Version](https://img.shields.io/badge/python-3.6%2B-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A cross‑platform CLI tool that lets you download **`.tgz`** packages directly from any **npm‑style Unity Package Manager (UPM) registry** – including the official Unity registry, OpenUPM, or your own custom server.

No Unity Editor required. Perfect for offline backups, CI/CD pipelines, or manual inspection of package contents.

## Features

- ✅ **Download any UPM package** – works with `packages.unity.com`, `package.openupm.com`, or any custom registry.
- ✅ **Proxy support** – set an HTTP/HTTPS proxy (e.g. `127.0.0.1:1080`) or use direct connection.
- ✅ **Interactive CLI** – choose package version, show changelog/dependencies, view all available versions.
- ✅ **No external dependencies** – uses only Python’s standard library.
- ✅ **Cross‑platform** – Windows, macOS, Linux.
- ✅ **Coloured output** for better readability.
- ✅ **Progress indicator** during download.

## Installation

<!-- ### From PyPI (recommended)

```bash
pip install unity-package-downloader
```

Then run:

```bash
unity-package-downloader
``` -->

### From source / GitHub

```bash
git clone https://github.com/ahmadreza-hadidi/unity-package-downloader.git
cd unity-package-downloader
pip install .
```

Or run directly without installing:

```bash
python unity_package_downloader.py
```

## Usage

Start the tool by typing:

```bash
unity-package-downloader
```

You will be guided through three simple steps:

1. **Proxy configuration** – enter e.g. `127.0.0.1:1080` or leave empty for no proxy.
2. **Repository URL** – type the base URL of the UPM registry, e.g.:
   - `https://packages.unity.com` (default if you press Enter)
   - `https://package.openupm.com`
   - `https://my-private-registry.example.com`
3. **Package name** – e.g. `com.unity.project-auditor`.

After entering a valid package name, the **package menu** appears:

```
--- Package: com.unity.project-auditor ---
Latest version: 2.0.0
1. Show full package info
2. List all versions
3. Select version to download
4. Back to main (change package or repository)
```

- **Option 1** – displays description, display name, latest version.
- **Option 2** – lists every available version.
- **Option 3** – lets you pick a version, optionally shows its dependencies & changelog, then downloads the `.tgz` file to your current directory.

Type `back` at the package prompt to change the repository.  
Type `exit` or press `Ctrl+C` to quit.

### Example session

```console
$ unity-package-downloader

=== Universal Package Downloader ===
Supports any npm‑style registry (Unity, OpenUPM, custom)

--- Proxy Configuration ---
Enter proxy address (host:port) or leave empty for none:
Proxy: 

--- Repository Selection ---
Enter the base URL of the npm‑style registry (e.g. https://packages.unity.com)
Leave empty to use Unity official registry.
Repository URL: https://package.openupm.com

Package name (or 'back' to change repo, 'exit' to quit): com.cysharp.unitask
Fetching data from https://package.openupm.com for 'com.cysharp.unitask'...

--- Package: com.cysharp.unitask ---
Latest version: 2.5.0
...
```

## How it works

The tool fetches the package metadata from `{repository_url}/{package_name}`, which returns a JSON document structured like an npm registry.  
It then extracts the `dist.tarball` URL for the selected version and downloads the file.

## Development

### Running from source

```bash
python unity_package_downloader.py
```

### Building the package

```bash
python setup.py sdist bdist_wheel
```

### Installing locally for development

```bash
pip install -e .
```

## Troubleshooting

- **`HTTP Error 404`** – The package name may be misspelled, or the repository URL does not follow the `/{package_name}` convention.
- **`Network error`** – Check your proxy settings or internet connection.
- **Download fails** – The tarball URL might be behind authentication (not supported by this tool).

## Contributing

Pull requests and issues are welcome. Please ensure compatibility with Python 3.6+ and keep dependencies to the standard library.

## License

[MIT](LICENSE)

## Acknowledgements

- Unity Technologies for the UPM registry API.
- OpenUPM for providing an alternative registry.