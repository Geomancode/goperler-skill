# Security and privacy

## Supported version

The current `main` branch is supported.

## Reporting

Report security or privacy problems privately to the repository owner through GitHub's private vulnerability reporting feature when available. Do not open a public issue containing a user's photo, local path, access token, private repository URL, or generated portrait.

## Data handling

- The deterministic scripts process local files and do not upload images.
- Optional image-generation stages may use the configured model provider; review that provider's data policy before sending sensitive photos.
- Remove EXIF metadata when publishing examples.
- Never commit `.env` files, tokens, browser profiles, user photos, masks, generated portraits, or construction outputs derived from private inputs.

