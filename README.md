# Morphe AutoBuilds

Personal, curated Android patch builds using [Morphe](https://github.com/MorpheApp).
A local runner builds every entry in `patch-config.json` daily and publishes the
signed APKs to GitHub releases (one release per app) when a patch bundle changes. The GitHub
Actions workflow is disabled (`.github/workflows/patch.yml.disabled`); rename it
back to `patch.yml` to re-enable it. Rebuild on demand with
`docker-compose run --rm -e FORCE_BUILD=1 builder once`.

## Available builds

<!-- available-builds:start -->
| App | Patches | Architecture | Release | Obtainium |
| --- | --- | --- | --- | --- |
| Brave | [Kveld](https://codeberg.org/kveld9/kveld-morphe-patches) | arm64-v8a | [1.101.68](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v1.101.68) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.brave.browser%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Brave%2520%2528Kveld%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Ebrave-%255C%2522%257D%2522%257D) |
| CapCut | [kveld Extra](https://git.kvkdns.org/kveld9/kveld-extra-morphe-patches) | arm64-v8a | [20.7.0-p1.38.1](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v20.7.0-p1.38.1) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.lemon.lvoverseas%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522CapCut%2520%2528kveld%2520Extra%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Ecapcut-%255C%2522%257D%2522%257D) |
| ChatGPT | [Loki Patches](https://github.com/lokesh-sparrow/loki-patches) | arm64-v8a | [1.2026.342-p3.10.1](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v1.2026.342-p3.10.1) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.openai.chatgpt%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522ChatGPT%2520%2528Loki%2520Patches%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Echatgpt-%255C%2522%257D%2522%257D) |
| Chess.com | [Noam's Patches](https://github.com/ImNoammm/Noams-Morphe-Patches) | universal | [4.10.29-googleplay-p1.6.3](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v4.10.29-googleplay-p1.6.3) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.chess%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Chess.com%2520%2528Noam%2527s%2520Patches%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Echess-%255C%2522%257D%2522%257D) |
| Chessable | [JCapretta](https://github.com/JCapretta/chessable-patches) | arm64-v8a | [3.0.4](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v3.0.4) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.chessable.chessable%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Chessable%2520%2528JCapretta%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Echessable-%255C%2522%257D%2522%257D) |
| Chessis | [Brokenn](https://github.com/vippium/brokenn-patches) | arm64-v8a | [22.3-p1.7.0](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v22.3-p1.7.0) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.chessimprovement.chessis%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Chessis%2520%2528Brokenn%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Echessis-%255C%2522%257D%2522%257D) |
| Discord | [Bettercord](https://github.com/Kevz-ozz/Bettercord-Patches) | universal | [357.17](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v357.17) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.discord%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Discord%2520%2528Bettercord%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Ediscord-%255C%2522%257D%2522%257D) |
| Facebook | [HushFacebook](https://github.com/SysAdminDoc/Hushfacebook) | arm64-v8a | [589.0.0.103.55-p0.28.0](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v589.0.0.103.55-p0.28.0) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.facebook.katana%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Facebook%2520%2528HushFacebook%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Efacebook-%255C%2522%257D%2522%257D) |
| Gboard | [JasonWu](https://github.com/jasonwu1994/Gboard-patches) | arm64-v8a | [18.8.3.1022711984-release-arm64-v8a](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v18.8.3.1022711984-release-arm64-v8a) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522dev.jason.com.google.android.inputmethod.latin%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Gboard%2520%2528JasonWu%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Egboard-%255C%2522%257D%2522%257D) |
| Gmail | [BearInMindCat](https://github.com/bearinmindcat/morphe-patches) | arm64-v8a | [2026.11.02.1012472355.Release-p2.10.6](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v2026.11.02.1012472355.Release-p2.10.6) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522org.ungoogled.android.gm.microg%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Gmail%2520%2528BearInMindCat%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Egmail-%255C%2522%257D%2522%257D) |
| Google Maps | [BearInMindCat](https://github.com/bearinmindcat/morphe-patches) | arm64-v8a | [26.44.06.1006895251-p2.10.6](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v26.44.06.1006895251-p2.10.6) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522org.ungoogled.android.apps.maps%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Google%2520Maps%2520%2528BearInMindCat%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Emaps-%255C%2522%257D%2522%257D) |
| Home Workout | [Rushiranpise](https://github.com/rushiranpise/morphe-patches) | arm64-v8a | [1.7.9-p1.24.0](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v1.7.9-p1.24.0) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522homeworkout.homeworkouts.noequipment%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Home%2520Workout%2520%2528Rushiranpise%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Ehomeworkout-%255C%2522%257D%2522%257D) |
| Instagram | [HushGram](https://github.com/SysAdminDoc/HushGram) | arm64-v8a | [459.0.0.47.68](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v459.0.0.47.68) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.instagram.android%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Instagram%2520%2528HushGram%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Einstagram-%255C%2522%257D%2522%257D) |
| JellyWatch TV | [FranticG33k](https://github.com/franticg33k/morphe-patches) | arm64-v8a | [1.0.REV-0570-p1.8.2](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v1.0.REV-0570-p1.8.2) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.jellywatch.tv%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522JellyWatch%2520TV%2520%2528FranticG33k%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Ejellywatchtv-%255C%2522%257D%2522%257D) |
| LinkedIn | [Loki Patches](https://github.com/lokesh-sparrow/loki-patches) | universal | [4.1.1283-p3.10.1](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v4.1.1283-p3.10.1) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.linkedin.android%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522LinkedIn%2520%2528Loki%2520Patches%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Elinkedin-%255C%2522%257D%2522%257D) |
| Picsart | [Rushiranpise](https://github.com/rushiranpise/morphe-patches) | arm64-v8a | [30.7.8-p1.24.0](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v30.7.8-p1.24.0) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.picsart.studio%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Picsart%2520%2528Rushiranpise%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Epicsart-%255C%2522%257D%2522%257D) |
| Quranify | [HxReborn](https://github.com/hxreborn/morphe-patches) | arm64-v8a | [2.4.0-p1.109.0](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v2.4.0-p1.109.0) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.mchutov.Quranify%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Quranify%2520%2528HxReborn%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Equranify-%255C%2522%257D%2522%257D) |
| Reddit | [Adobo](https://github.com/jkennethcarino/adobo) | arm64-v8a | [2026.47.0-p2.0.1](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v2026.47.0-p2.0.1) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.reddit.frontpage%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Reddit%2520%2528Adobo%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Ereddit-%255C%2522%257D%2522%257D) |
| Slack | [Slick Android](https://github.com/3kh0/slick-morphe) | arm64-v8a | [26.12.20.0-p1.2.1](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v26.12.20.0-p1.2.1) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.Slack%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Slack%2520%2528Slick%2520Android%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Eslack-%255C%2522%257D%2522%257D) |
| Sticker.ly | [WaggBR](https://github.com/WaggBR/Wagg13Patch_Morphe) | arm64-v8a | [3.40.1-p1.2.0](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v3.40.1-p1.2.0) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.snowcorp.stickerly.android%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Sticker.ly%2520%2528WaggBR%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Estickerly-%255C%2522%257D%2522%257D) |
| Strava | [Rushiranpise](https://github.com/rushiranpise/morphe-patches) | arm64-v8a | [480.15-p1.24.0](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v480.15-p1.24.0) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.strava%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Strava%2520%2528Rushiranpise%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Estrava-%255C%2522%257D%2522%257D) |
| SwiftKey | [Hoomans](https://github.com/arandomhooman/hoomans-morphe-patches) | arm64-v8a | [9.13.13.5-p1.54.0](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v9.13.13.5-p1.54.0) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.touchtype.swiftkey%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522SwiftKey%2520%2528Hoomans%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Eswiftkey-%255C%2522%257D%2522%257D) |
| Telegram | [HushTelegram](https://github.com/SysAdminDoc/HushTelegram) | universal | [13.4.6-p0.0.29](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v13.4.6-p0.0.29) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522org.telegram.messenger%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Telegram%2520%2528HushTelegram%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Etelegram-%255C%2522%257D%2522%257D) |
| Termius | [Rushiranpise](https://github.com/rushiranpise/morphe-patches) | arm64-v8a | [7.11.2-p1.24.0](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v7.11.2-p1.24.0) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.server.auditor.ssh.client%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Termius%2520%2528Rushiranpise%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Etermius-%255C%2522%257D%2522%257D) |
| TikTok | [HushFeed](https://github.com/SysAdminDoc/hushfeed) | arm64-v8a | [48.2.1](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v48.2.1) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.zhiliaoapp.musically%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522TikTok%2520%2528HushFeed%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Etiktok-%255C%2522%257D%2522%257D) |
| Truecaller | [Heval](https://github.com/heval99/Heval-Morphe-Patches) | arm64-v8a | [26.49.9-p3.6.0](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v26.49.9-p3.6.0) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.truecaller%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Truecaller%2520%2528Heval%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Etruecaller-%255C%2522%257D%2522%257D) |
| Waze | [Forsigh](https://github.com/Forsigh/waze-patches) | arm64-v8a | [5.29.5.0-p0.30.79](https://github.com/ilaumjd/Morphe-AutoBuilds/releases/tag/v5.29.5.0-p0.30.79) | [Add to Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium%3A%2F%2Fapp%2F%257B%2522id%2522%253A%2522com.waze%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fgithub.com%252Filaumjd%252FMorphe-AutoBuilds%2522%252C%2522author%2522%253A%2522ilaumjd%2522%252C%2522name%2522%253A%2522Waze%2520%2528Forsigh%2529%2522%252C%2522additionalSettings%2522%253A%2522%257B%255C%2522apkFilterRegEx%255C%2522%253A%255C%2522%255Ewaze-%255C%2522%257D%2522%257D) |

All 27 apps at once: download [obtainium-apps.json](https://raw.githubusercontent.com/ilaumjd/Morphe-AutoBuilds/main/obtainium-apps.json) and import it in Obtainium (Import/Export → Import).
<!-- available-builds:end -->

Every app has its own release, tagged with its version (for example `v47.1.4`) and
titled `<App> <version>`, holding only that app's newest APK. Each Obtainium link opens
Obtainium with this repository prefilled and an APK filter (`^<app>-`) that picks the
app's release. Obtainium reads the release tag as the version, so it compares the real
version with the installed one and only offers an update when there is one. Confirm the
import to add the app.

ARM64 builds are preferred; an app is published as `universal` only when no ARM64
original could be obtained. The Google Maps build is
installed as `org.ungoogled.android.apps.maps`, next to the stock app.

## Add an app

1. **Add a build entry** in `patch-config.json`:

   ```json
   {
     "patch_list": [
       { "app_name": "your-app", "source": "your-source", "title": "Your App", "arches": ["arm64-v8a"] }
     ]
   }
   ```

   `arches` accepts `arm64-v8a`, `armeabi-v7a`, and `universal`. An
   `arm64-v8a` entry automatically retries as universal only when its ARM64
   build cannot be produced.

   `title` is the display name used in the README table. Add `"package"` only when
   the patched app installs under a different package id than the store app.

2. **Describe where to download the app** in `apps/<store>/<app_name>.json`.
   Stores are tried in order: APKMirror, Aptoide, Uptodown, APKPure; an app with an
   `apps/github/<app>.json` uses GitHub only. A store without its own file reuses
   the `package`/`version` from another store's file. Example:

   ```json
   {
     "org": "publisher",
     "name": "your-app",
     "type": "APK",
     "arch": "universal",
     "dpi": "nodpi",
     "package": "com.example.app",
     "version": ""
   }
   ```

   `version` pins the app version. Leave it out to build the newest version
   the patch bundle declares compatible.

   Store-specific notes:

   - **APKPure** (`apps/apkpure/<app>.json`) needs the app's slug and package from
     its `apkpure.com/<name>/<package>` URL: `{ "name": "<name>", "package": "<package>" }`.
     Pages are rendered through trawl.
   - **GitHub** (`apps/github/<app>.json`) is for apps whose vendor publishes APKs on
     GitHub releases: `{ "package": "com.brave.browser", "repo": "brave/brave-browser",
     "tag": "v{version}", "assets": { "arm64-v8a": "BraveMonoarm64.apk" } }`. `tag` is the
     release tag of a version and `assets` maps an architecture to the asset name; an
     architecture without an asset is not served instead of falling back to another ABI.
     A published `<asset>.sha256` is verified before the APK is stored.
   - **APKMirror** `release_prefix` is the release slug without the version, e.g.
     `microsoft-swiftkey-ai-keyboard` for `…-9-13-13-5-release`. Set
     `"match_version_code": true` when the app has many same-version builds (e.g.
     Instagram) to pick the build whose version code the patches list.

3. **Define the patch source** in `sources/<source>.json`: a display name
   (used in the APK filename), the Morphe CLI release and the patch bundle
   release. `tag` is `latest`, `prerelease` or an explicit tag.

   ```json
   [
     { "name": "your-source" },
     { "user": "MorpheApp", "repo": "morphe-cli", "tag": "latest" },
     { "user": "owner", "repo": "patch-bundle", "tag": "latest" }
   ]
   ```

4. **Optionally select patches** in `patches/<app_name>-<source>.txt`, one per
   line:

   ```text
   - Patch to disable
   + Patch to enable
   + Patch with options {key=value, other=value}
   ```

## Build and release

_The "Available builds" table above is generated: after changing `patch-config.json` or
publishing a build, run `docker-compose run --rm --no-deps --entrypoint python builder scripts/generate_readme_table.py`
(add `--check` to only verify) and commit the result._

The local runner (see below) builds daily at 21:00 UTC (04:00 WIB). Each successful build is
published by `scripts/publish_releases.py` to the app's own release: the release is
retagged `v<version>` (suffixed `-<app>` only if another app already uses that tag),
renamed `<App> <version>`, and the APK replaces the previous one, so a release only holds
the newest build. Every build also records which patches it applied and which it left off
(the CLI's own report, plus any custom `patches/<app>-<source>.txt` rules): it is saved next to
the APK as `apks/patched/<apk>.patches.json`, printed in the run log, and added to the release
notes under "Patches applied" and "Patches off". The patch state is kept on a prerelease
tagged `state`, which Obtainium skips. The run fails if any entry could not be built.
`scripts/prune_release_assets.py` (with `--dry-run` to preview) cleans up stray older
builds by hand. Local copies in `apks/patched/` are never deleted.

Local build (needs Python 3.11+, Java 21 and Android build-tools for `apksigner`):

```bash
pip install -r requirements.txt
python -m src download                            # download/cache every original APK
python -m src patch                               # patch only APKs already in the cache
python -m src                                     # download and patch every entry
APP_NAME=your-app ARCH=arm64-v8a python -m src download  # one app / arch
```

## APK folders

All APKs live under `apks/` (ignored by Git):

```text
apks/
  original/   <app>-<arch>-original-v<version>.<ext>   (.apk, .apks, .apkm or .xapk)
  patched/    <app>-<arch>-<source>-v<version>-<UTC date>.apk
```

An original is only used for the architecture it was requested for: a file whose native
libraries do not include the requested ABI (for example an x86-only APK for `arm64-v8a`)
is refused when downloaded and ignored, never deleted, when found in the folder.
The pipeline never deletes anything in either folder. It finds an original purely
by its name (for example `tiktok-arm64-v8a-original-v47.1.4.apk`), so a stock APK
you place there by hand with the right name is used as-is. Originals are reused
by later builds of the same app, version, and architecture, and `python -m src
patch` never downloads a base APK; it only uses `apks/original/`. Patched
builds accumulate, and only the APKs built in the current run are published to
the release (a rebuild on the same day overwrites that day's file of the same
name). Override the locations with `APKS_DIR`, `ORIGINAL_APKS_DIR` or
`PATCHED_APKS_DIR`.

Old patched builds pile up in `apks/patched/`. To remove every patched build (with its
`.idsig` and patch report) that is not the one published on its app's release, run
`docker-compose run --rm --no-deps --entrypoint python builder scripts/clean_patched.py --dry-run`
and then without `--dry-run`. Builds of apps without a release yet and everything in
`apks/original` are left alone.

To prune offline instead (no `gh`, runs on the host with plain `python3` from any
directory), keep only the newest N builds of each app/arch/patch source with `--keep N`.
Add `--originals K` to also keep only the K highest original versions per app/arch;
originals that a remaining build was made from are always kept:
`python3 scripts/clean_patched.py --keep 2 --originals 1 --dry-run`.

The builder container runs this prune itself every `CLEAN_EVERY_DAYS` days (default 7,
`0` disables), right after that day's build, with `CLEAN_KEEP` / `CLEAN_ORIGINALS`
(default 1 / 1), and posts the result to ntfy. Run it on demand with
`docker-compose run --rm --no-deps builder clean`.

To fetch an original from a specific direct link instead of querying an app
store, add a pinned `version` and `download_url` to that app's store
configuration, or use a one-off `APK_URL` environment variable:

```bash
APP_NAME=your-app SOURCE=your-source ARCH=arm64-v8a \
APK_URL='https://example.com/your-app.apk' python -m src download
```

## Local Void Linux runner

`docker-compose.yml` runs the pipeline in a persistent container and keeps base
APK downloads and patched builds in the local `apks/` folder. It checks for patch updates on
startup and every day at 21:00 UTC (04:00 WIB), then publishes successful builds to
their GitHub releases (one per app).

Create a `.env` file beside `docker-compose.yml` with a GitHub token that can
write repository releases:

```text
GH_TOKEN=github_pat_...
```

The runner runs as user 1000:1000 so the files it writes (`apks/`, downloaded
tools) belong to you. If your ids differ, add `PUID=` and `PGID=` lines to `.env`.

Start the runner with `docker-compose up -d --build`. To run it once manually,
use `docker-compose run --rm builder once`.

## Signing

APKs are signed with `keystore/public.jks` by default. To use your own key, set
`KEYSTORE_PATH`, `KEYSTORE_PASSWORD` and `KEYSTORE_ALIAS`. Changing the key
means existing installs must be uninstalled before updating.
