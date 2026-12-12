# Starter Collection

The prototype uses 25 Wikimedia Commons images: five each for golden retriever, domestic cat, waterfall, bicycle, and sunset search topics. The collection is deliberately small so we can check the retrieval flow before preparing the larger final collection.

`metadata.json` is the frozen selection. It records each file's Commons page, author attribution, credit, license name and URL when supplied, download URL, and local path. Topic labels describe discovery queries and are not verified relevance judgments. Retrieval uses image pixels and the user's query, not titles or topic labels.

## Preparation

From the project root:

```powershell
.\.venv\Scripts\python.exe -m scripts.prepare_data
```

Existing metadata is reused. `--per-category` controls the count only when metadata does not exist. Preserve the current manifest if creating a different collection. Commons search results can change, so the checked-in manifest determines the reproducible selection.

The script accepts JPEG and PNG source images whose Commons metadata reports CC BY, CC BY-SA, CC0, or public-domain status. It downloads thumbnails and converts them to RGB JPEG. The manifest records this conversion. The selection includes attribution and share-alike licenses: preserve each image's applicable terms and source attribution when distributing images. Consult the individual source pages before submission; the filter is a preparation aid.

Downloaded images, model files, and embeddings are excluded from Git and can be recreated with the documented commands. Source licenses apply to images independently of the project source code. Keep `metadata.json` with any distributed collection. Add visible source and attribution links to the planned gallery.

API references:

- [Wikimedia Commons API](https://commons.wikimedia.org/w/api.php)
- [MediaWiki imageinfo API](https://www.mediawiki.org/wiki/API:Imageinfo)
- [Commons reusing content guidance](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia)
