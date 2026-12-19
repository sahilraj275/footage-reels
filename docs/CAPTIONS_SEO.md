# Footage reel captions

## Current standard — relatable + SEO (user request 2026-12-16)

User: captions must not read like "xyz song lyrics"; make them relatable to each reel's content, short and brief, SEO optimized, with multiple hashtags, keywords and tags on YouTube and Instagram, to grow views, engagement and reach. This supersedes the 2026-12-08 editorial rules below wherever they conflict. Apply it to every new reel's Captions pack.

- Catalog: `config/captions_2026-12-16.json` (one row per Desktop reel folder; `same_as` for variant exports). Builder: `python engine/build_captions_relatable.py [--sync]`. It validates, backs up differing old files to `reports/captions/2026-12-16/previous/`, writes Desktop + matching `input/<Project>/Captions` + (with `--sync`) existing Drive folders, SHA-checked. Alt text and private notes carry over from the previous files via `reports/captions/2026-12-16/extracted.json`.
- Caption shape (both platforms): a relatable Roman Hindi/Urdu hook line with one emoji that names the viewer's own situation, one short supporting line, then `🎵 <song/poem> lyrics — <audible line>` so the searchable keyword lands in the first ~125 characters, one send/save/tag invitation, short credits, `Edit: @scenebysahil`.
- Instagram: exactly 5 hashtags in the caption (Instagram has been reported to enforce a 5-per-post cap since Dec 2025; more may be rejected). Two 5-tag rotation sets (B/C) and a search-keyword line live outside the caption. Instagram search reads caption text, so keywords go in the wording, not in extra hashtags.
- YouTube Shorts: keyword-first title <=100 chars with emoji and a "lyrics status / shayari status / old song status" suffix where it fits; description = hook + song line + credits + subscribe line + one short 🔎 keyword line (5 phrases, no keyword wall: YouTube spam policy) + 10–15 hashtags (first three show above the title: song tag, category tag, #Shorts). YouTube ignores all hashtags on a video with more than 60. Studio tags <=500 chars: spelling variants from YouTube autocomplete (India) plus category terms.
- Keep: no #viral/#fyp/#explore/#trending; no unverified singer/performer credits or artist hashtags for unverified recordings; original-composition credits only where verified; stock footage credited as stock; no claim the editor filmed clips; no promised reach.
- Research 2026-12-16: YouTube autocomplete (India) showed strong "lyrics status", "shayari status", "black screen status" patterns and spellings such as "dil ibadat", "alfaz", "muh zubani na jatata ki", "yaadein pagal kar deti hai". These are spelling/phrasing signals, not search-volume data.

## History — 2026-12-08 pack (superseded editorial rules)

User request, 2026-12-08: create Instagram captions and YouTube titles/descriptions/hashtags for all 11 finished footage reels and sync them inside each video folder. Page identity is the existing @scenebysahil watermark. This is separate from the illustrated @alfaaz.in.motion project.

## Files and reproduction

Each delivered reel has `Captions/Instagram_Reels.txt` and `Captions/YouTube_Shorts.txt` on Desktop and in the matching `H:/My Drive/Footage Reels/<Reel>` folder. Canonical copies also live in `input/<Project>/Captions`. Only the 22 caption files are copied; videos, covers, source footage and previous revisions are preserved.

The editable catalog is `config/captions_2026-12-08.json`. Run `python engine/build_caption_pack.py --research --sync` to regenerate, validate and copy. Existing different caption files are backed up under `reports/captions/2026-12-08/previous` before replacement. Sync is scoped robocopy with source/Desktop/Drive SHA256 verification; no UI. The receipt distinguishes verified Drive-folder copies from independently confirmed cloud completion.

Instagram files contain one copy-ready caption with exactly five relevant hashtags, a separate English pinned comment, alt text and private posting notes. YouTube files contain a search-focused title, unique copy-ready description with three relevant hashtags, separate Studio tags, a pinned comment and private notes. Tags are not a block to paste into the description. Notes disclose remaining recording uncertainty without putting internal workflow details into public captions.

## Editorial decisions

- Put a natural emotional opening before a recognizable song/lyric phrase on Instagram. Put the song or audible searched phrase first in the YouTube title. Describe what each actual video contains and who its feeling is for.
- Keep a single fitting save/send invitation; use an easy, reel-specific pinned question. Do not promise virality, invent performance figures or label a phrase high-volume from autocomplete alone.
- Use five specific Instagram hashtags and three YouTube hashtags. Avoid unrelated artist tags, #viral, #fyp, #explore and generic keyword walls. Keep spelling variants in the optional YouTube tags field.
- Titles <=100 characters, Instagram caption <=2200, YouTube description <=5000, conservative Studio tag text <=400. Validate full coverage of the 11 delivered UPLOAD reels; SMALL/review exports are not additional reels.
- The lyric excerpts and scene summaries were read from this project's supplied-audio transcriptions, final layouts and delivery history. No full song lyric transcription is added. Preserve user-confirmed wording and avoid uncertain lines.
- Credits explicitly identify the original composition; they do not assert who sang or remixed the downloaded excerpt. Phir Se and Kis Haq Se use their audible phrases without guessing an official title or singer. Quote authors and quote background music remain unverified and receive no guessed attribution. A download filename is not evidence of a scripture attribution.
- The two quote reels are promoted as quotes rather than song lyrics. Do not use AI/animation claims for real stock footage. Do not imply the editor filmed the stock clips or invent travel locations.

## Research and limits (checked 2026-12-08)

Public YouTube/Google autocomplete (India, English) for two phrases per reel is archived in `reports/captions/2026-12-08/autocomplete.json`. Empty results and network failures remain visible. This provides spelling suggestions, not search-volume statistics or guaranteed reach. No connected channel Analytics or account Insights were available for keyword-volume validation.

The actual lookup returned the `tere badle mein ro leta` spelling, so that spelling leads public metadata and `main` remains an optional tag. The long Phir Se refrain had no YouTube suggestions while `phir se aansu aankh mein aaye` did, so the latter leads its final title. Kis Haq Se's two phrases and several exact quote queries had no suggestions; retain the actual content rather than invent a trending song association. Suggestions for Woh Baharein mentioning Qazi Touqeer do not establish that he sings the supplied recording.

YouTube recommends unique descriptions with one or two main keywords in the title and description: https://support.google.com/youtube/answer/12948449?hl=en . Search also considers the match with the actual video and audience response: https://support.google.com/youtube/answer/141805?hl=en . Tags mainly help with misspellings; title, thumbnail and description matter more: https://support.google.com/youtube/answer/146402?hl=en . Hashtags must relate to the content: https://support.google.com/youtube/answer/6390658?hl=en . Current reporting on Instagram's five-hashtag change and recommendation for specific tags: https://cincodias.elpais.com/smartlife/lifestyle/2025-12-19/instagram-va-a-limitar-el-uso-de-hashtags-para-evitar-el-spam-en-las-publicaciones.html .

Original-song sources are recorded per reel in the catalog. Primary/distributor sources include Ahmed Jahanzeb's official Tera Mera Hai Pyar Amar video, Saahel's official Baarish Mein Phir video, Gajendra Verma's official artist audio, Saregama's original-song listing, original label reporting and Apple Music/Qobuz listings. These establish composition credits, not the downloaded singer/mix. Prior tentative title/singer guesses are not silently upgraded to recording identification.

No social publishing, message sending, account changes or media rerendering is part of this request. After posting, use actual search terms, retention, shares and saves to assess the metadata; no virality or lift has been measured for this pack.
