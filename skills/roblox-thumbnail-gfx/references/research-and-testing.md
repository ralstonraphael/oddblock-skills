# Research and testing

Reviewed all six original-language caption tracks and sampled 15 frames across them. The screenshots are examples to learn from. Creator reports and views or concurrent players do not establish a competitor's CTR.

| Source | What to apply |
| --- | --- |
| [gfxrhino · How to Make HIGH CTR Roblox GFX](https://youtu.be/GyoA8dHKdZw?t=252) | Main production reference. Export and rig actual assets, stage and light the shot, isolate the characters, props and set, then grade, add purposeful highlights and text. [Compositing example](https://youtu.be/GyoA8dHKdZw?t=456). |
| [Tap · How my Roblox Game hit 10%+ CTR](https://youtu.be/dgMlDAYesQw?t=418) | Show the verb in the game's name and tell one story. His bakery campaigns suggest testing a detailed subject against a simpler Roblox backdrop and a first-person angle where it matches play. His reported CTR is specific to his campaigns. |
| [Tizzy · How I Make High Quality Roblox Thumbnails with AI](https://youtu.be/az7em1IoBhA?t=333) | Judge at mobile size. Test distinct shots and emotions, simplify the set, and enlarge the thing players need to recognize. Use the storyboard and iteration advice with manual GFX. |
| [Tizzy · How I Make My Roblox Games Go Viral Everytime](https://youtu.be/4ms4cp2mrtM?t=101) | Check demand for the core action. Show a recognizable genre with a distinct mechanic and make the first minutes easy to understand. [Readability](https://youtu.be/4ms4cp2mrtM?t=536). |
| [Tizzy · New Roblox Algorithm Changes June 2026](https://youtu.be/pu2o80prNV8?t=523) | Read the funnel from impression to play, early exits and repeat play. Target the step that is losing players. Confirm exact labels in the Roblox dashboard. |
| [Tizzy · The #1 Reason Nobody Finds Your Roblox Game](https://youtu.be/dUmh6GAvJ-E?t=408) | Fishing-clone example. Learn which concepts the audience already recognizes, then give it an original reason to choose this experience. Keep the title, visual, and actual mechanic aligned. |

## Reuse before building

- [Roblox's official avatar resources](https://github.com/Roblox/creator-docs/blob/main/content/en-us/avatar/resources.md) are the starting point for generic rigs. [rbx-to-blender](https://github.com/sodawastaken/rbx-to-blender) can bridge avatar meshes, textures, and joints when native export is insufficient. [Prism](https://github.com/twistedsignal/prism) is useful for model icons with a Studio-to-Blender route. These are fallbacks to evaluate when an asset needs them.
- [Pillow](https://github.com/python-pillow/Pillow) can handle resizing, exact text, and contact sheets. [rembg](https://github.com/danielgatis/rembg) has a mature raster cutout tool when a 2D reference needs extraction. For real 3D renders, Blender alpha and Cryptomatte give cleaner control over the original silhouettes.
- [NanoThumbnail](https://github.com/yoanbernabeu/NanoThumbnail) and [thumbnail-studio](https://github.com/jqaisystems/thumbnail-studio) already cover brief-to-AI-image generation and variant management. [qptr.io](https://qptr.io/thumbnails) already covers Roblox feed previews and finding example art. A local editable Blender workflow fills the manual production need.

## Placement and measurement

- Refresh direct peer references for each new brief. Group by matching mechanic, audience, and placement. Note the observation date, game URL, surface, hook, size of the subject and readability. Search for the action verb as well as the genre. Distinguish public demand proxies from data for your own variants.
- Roblox experience thumbnails use 16:9 and a 1920×1080 export under 3 MB. Keep important content away from the bottom metadata area. Make a separate square 512×512 icon composition. Manage the Home network thumbnails and detail-page carousel as separate placements. [Roblox thumbnails](https://create.roblox.com/docs/production/publishing/thumbnails) · [Experience icons](https://create.roblox.com/docs/production/publishing/experience-icons)
- Measure sponsored CTR as clicks divided by impressions and compare plays and cost per play. Keep the campaign audience, placement and window comparable. Use a known control and different visual hypotheses. [Ads Manager](https://create.roblox.com/docs/production/promotion/ads-manager)
- Keep organic Home recommendations distinct. Roblox’s current discovery guide uses play-through rate, first-play bounce below 60 seconds and at 61–180 seconds, play days and playtime. The separate Thumbnail Personalization docs still describe qualified plays and QPTR by thumbnail. Record the metrics actually shown in the relevant view and their denominators. Personalization can send unequal traffic to different images, so read per-variant rates and audience mix alongside impressions. [Discovery](https://create.roblox.com/docs/discovery) · [Thumbnail personalization](https://create.roblox.com/docs/production/publishing/thumbnails#home-page-personalization)
