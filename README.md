# Ohsome Downloader

Ohsome Downloader is a QGIS plugin that lets you quickly extract OpenStreetMap (OSM) data for a given point in time, area of interest and filter, and add it directly to your QGIS project via the [ohsome API](https://docs.ohsome.org/ohsome-api/v1/). In the future the customization of the snapshot and later the customization of time intervals will be integrated.

## Why is it useful?

The plugin gives you user-friendly access to the ohsome API, so you can analyse the development of OSM data without writing any requests by hand. Insert your API Key, choose a date, an extent and a filter, and the result is loaded as a layer into your project.

## Features

- Define the **area of interest** with an extent widget
- Filter OSM features with an **ohsome topic**
- Uses **latest** possible date to extract the data (will be customizable in future)
- Add the downloaded data directly as a layer to your QGIS project

## Documentation

| Field | What to enter |
|-------|---------------|
| **API key** | Your personal ohsome API key. It is required for every request and is free. Sign up at [account.heigit.org](https://account.heigit.org) and paste the key into the plugin dialog. |
| **Extent** | The area of interest. Only OSM data inside this extent is downloaded. |
| **Topic** | A predefined set of filters (e.g. healthcare, transport), so you don't have to write a filter yourself. |
| **Date** | The point in time for which the OSM data is extracted. For now the default is set to latest, which is displayed in the UI. |

Tip: Large extents combined with broad filters can take a long time or exceed your quota.

More details: [ohsome API documentation](https://docs.ohsome.org/ohsome-api/v2-rc/) or [Swagger ohsome-api](https://api.heigit.org/docs/?urls.primaryName=ohsome+API)

## Requirements

- QGIS 4.0 or newer
- An internet connection (the plugin sends requests to the ohsome API)
- HeiGIT free Standard API key

## How do I get started?

### Installation

**From the QGIS Plugin Manager** (once published):

1. In QGIS, open `Plugins` → `Manage and Install Plugins…`
2. Search for **Ohsome Downloader**
3. Click `Install Plugin`

**From source:**

1. Clone this repository:
2. Copy (or link) the `OhsomeDownloader` folder into your active QGIS plugin directory
3. Restart QGIS and enable the plugin in the Plugin Manager

### Usage

1. Generate a [free Standard API key](https://account.heigit.org)
2. Open the plugin via the toolbar icon or the `Plugins` menu
3. Insert your API key, choose a date, set the extent and choose the topic to select a ohsome filter
4. Click `Download`
5. The extracted data is added to your project as a new layer

## Where do I get help?

- Questions about the ohsome API or this plugin: ohsome@heigit.org
- Bugs and feature requests: please open an [issue](https://github.com/TKleinwort/ohsome-downloader-qgis-plugin/issues)
- API documentation: https://docs.ohsome.org

## Who maintains it?

Ohsome Downloader is maintained by Technical Innovation Team, HeiGIT.

## Contributing

Contributions are welcome. Please open an issue to discuss larger changes first. Code is checked with [Ruff](https://docs.astral.sh/ruff/), so please run `ruff format` and `ruff check` before opening a pull request.

## License

This project is published under the GPL v2 license, see LICENSE for details.

By using this plugin, you also agree to the [terms and conditions](https://account.heigit.org/info/tos) of ohsome.

## Acknowledgements

Data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), provided via the [ohsome API](https://docs.ohsome.org) by [HeiGIT](https://heigit.org).
