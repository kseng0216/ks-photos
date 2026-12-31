# KS Lelong daily listing update · Runbook (for the scheduled task)

Goal: bring the Sarawak auction list up to date, then report to KS in Traditional Chinese.
- Page: artifact "Sarawak 拍賣屋總表", slug `1ea7a9ae-072d-40be-b35c-427dd8537c69`, public URL kslelongswk.netlify.app.
- The report must be short, in Traditional Chinese, sent with SendUserMessage. The task has phone push on, so KS gets it on his phone.

## Hard rules
- Re-check ALL 9 sources every run. Every site or link that fails to open MUST go in the report.
- Only change this artifact's `data.json`, `index.html` and `img/`. Never post to Facebook, never change other sites, never delete files.
- When unsure (possible duplicate, conflicting dates), do not change it; list it in the report for KS to decide.
- Never invent market values, sizes or other numbers. If there is no data, leave it out and mark the evaluation low confidence (`cf:"l"`).
- If the artifact version changes during the run, re-read the latest version and redo your changes on top of it; never overwrite someone else's changes.

## 0. Setup
1. Load all built-in browser tools with one ToolSearch: query `mcp__remote-devices__Claude_Browser__`, max_results 64. Then load the `anthropic-skills:built-in-browser` skill with the Skill tool.
   If the browser cannot be reached (computer asleep or Claude desktop app closed), stop. Send SendUserMessage「電腦或 Claude 桌面 app 沒開，這次沒有更新」and end.
2. Get the helper from the GitHub repo kseng0216/ks-photos (add_repo tool, owner kseng0216, repo ks-photos, access read; clone it as that tool's result says). It is `ks-lelong/ks_helpers.py`. Run it as `python3 -I <repo>/ks-lelong/ks_helpers.py <command>` (its docstring lists the commands). Never read or write folders on KS's computer.
3. `mcp__claude-artifacts__get_artifact` on the slug: note the version as base_version.
4. `mcp__claude-artifacts__read_file` with `paths: ["index.html","data.json"]`; copy both to `/home/claude/web/`.
5. No local backup is needed: every publish keeps the previous artifact version in its history.
6. TODAY = today's date in Asia/Kuching.

## 1. Past auctions
- `ks_helpers.py past TODAY` lists rows whose auction date is before today.
- For each, check its links for the result:
  - BidNow detail page HTML has `"ap_auction_result_id"`: 1 = called off (c), 2 = no bidder (u), 3 = sold (s), 4 = postponed (t).
  - LelongTips list cards start with Expired / No Bidder / Called Off / Sold.
  - If nothing is found, use n (no result published).
- `ks_helpers.py move N RC [sold price]` moves it to past results.
- If postponed and a new date is already known, change that row's `d` instead of moving it.
- Also re-check past-result entries from the last 10 days that still have rc n; if a result appears, edit that ex entry's `r`, `re`, `rc`, `note`, `ne` in data.json.

## 2. Check all 9 sources
Run `ks_helpers.py known` first for the known IDs. Do each step in the built-in browser with `javascript_tool` fetch (use the tabId from tabs_context).

1. **LelongTips**: open https://www.lelongtips.com.my/search/?state=Sarawak&sort=recent&page=1.
   - Fetch `/search/?state=Sarawak&sort=recent&page=1..15` until a page has no cards. Cards are `div.row.g-0.shadow.rounded`; slug comes from `a[href*="/property/"]`.
   - Skip cards that start with Expired / No Bidder / Called Off / Sold.
   - A slug not in the known list is new. Do not add "Pending Auction Date" items; only mention them in the report.
   - The detail page `/property/SLUG/x` has land area and restrictions (e.g. Native Land).
2. **BidNow**: open https://www.bidnow.my/properties/auction, then fetch `/properties/auction?state=Sarawak`.
   - The HTML has a line `var aps = {...};`. JSON.parse it: take the text up to the end of that line and strip the trailing semicolon.
   - Each `data[]` item has `id`, `auction_date`, `reserved_price`, `property.full_address`. An id not in the known list is new. Out-of-state addresses (e.g. Selangor) get mixed in; skip them.
3. **Ng Chan Mau**: open https://www.ngchanmau.com/property/search?state=Sarawak&page=1. Fetch pages 1–12 and take IDs with regex `/property/(\d{5,})`. IDs larger than `ncm_max` are new; open `/property/ID` for details.
4. **LelongSale**: open https://lelongsale.my/sarawak.
   - Scroll to the bottom about 15 times so all cards load.
   - Take IDs from links with regex `-(\d{5,})$`. IDs larger than `ls_max` are new. BV on the card is the bank value.
5. **WTWY**: open http://www.wtwy.com/properties/index/page:1 (http, not https).
   - Fetch `/properties/index/page:1..3` and take IDs with regex `properties/view/(\d+)`. IDs larger than `ww_max` are new.
   - Detail text starts at "Details Property Type". Skip for-sale-only items (no Reserve Price and no auction/tender date).
6. **Ehsan**: open https://www.ehsanauctioneers.com/Project/search?state=Sarawak, wait 2 s, and take REFs from `a[href*="projectDetails"]`. REFs not in `eh` are new; the detail page is `/Page/projectDetails/REF`.
7. **Praise Million**: open https://praisemillion.com.my/properties and read the main text (usually only a few items).
8. **Hong Leong**: open https://www.hlb.com.my/en/personal-banking/loans/property-auction-listing.html and wait 2.5 s.
   - Set state: `statesSelect` = `Sarawak`, also jQuery `.val('Sarawak').trigger('change')`. Click the visible Search button and wait 4 s.
   - Read the text from "Search Results" to "Disclaimer". If there is a page 2, click "2" and read again. If page 2 does not open, report it.
   - For items without their own link, use this list page's URL as `l`.
9. **CIMB**: page https://www.cimb.com.my/en/personal/day-to-day-banking/more-services/auction/cimb-property-auction.html.
   - Read the "Upcoming CIMB Property Auction" table: is the Sarawak row "Coming Soon" or downloadable?
   - fetch HEAD the master PDF `/content/dam/cimb/personal/documents/more-services/property-auction/printable-master-listing-en.pdf` and read `last-modified`. Only read the PDF if it is newer than the newest CIMB data in data.json.
   - **Do not use WebFetch for this PDF**: it returns a stale 2025 cache. Do not inject outside JS into the bank's page.
   - To read the PDF: first open another page in the browser, then open `PDF URL#page=36`. Sarawak comes after Sabah and before Selangor; the page number may shift, so try 36 first and search nearby if wrong. Read the table from screenshots, scrolling for the next page.

**When sources disagree (KS, 31 Dec 2026)**:
- Called off / withdrawn: follow Praise Million (it updates fastest). If Praise Million shows Called-off, mark it called off (c) even if BidNow or others still list it.
- Results (no bidder / sold): follow LelongTips. If an entry says called off but LelongTips shows No Bidder or Sold, use the LelongTips result.
- Always still list every such conflict in the report (under「有矛盾」: unit, what each site says, which one was used), so KS knows.

**Duplicates**: search rows and ex by address keywords (lot number, unit number, garden name).
- Already in rows: only add the link (append to `ls`, add the source name to `src`). If the date or reserve differs, **update it to the latest** and say so in the report.
- In ex but with a new date: it is a re-listing at a lower price. Add it as a new item, with `au` +1, and `f`/`ch` saying「第 N 次拍卖（上次 X 无人出价，降价）」.

## 3. Adding new items
- Write a JSON list to `/home/claude/new.json` and run `ks_helpers.py add /home/claude/new.json`.
- Each item needs at least: `d` (YYYY-MM-DD), `t` (Kuching / Miri / Sibu / Kota Samarahan / Bintulu / ...), `ty`, `p`, `a`, `l`, `src`, `c` (landed / apt / com / land), `g` ([lat, lon]), `gl` (area name; reuse a `gl` already used in rows where possible), `sc` (recommendation score 40–75).
- Add when available: `mv`, `bu`, `la`, `te`, `at`, `au`, `bk`, `f`/`fe` (Chinese/English tags), `ch`/`che`.
- Add a short `ev`: `{"loc":"p|m|r","cf":"l","mvz":..,"mve":..,"rtz":"没找到出租数据","rte":"No rental data found","amz":..,"ame":..,"nz":..,"ne":..,"s":[]}`.
  - `mvz`/`mve` may only use figures from the bank or the listing. If there are none, write「没有市价资料」/ "No market value data".
  - Chinese text in data.json is Simplified (the page itself is Simplified/English).
- `ad` is set to today automatically; the page's "new in last 3 days" filter uses it.

## 4. Update date and publish
1. Run `ks_helpers.py setdate TODAY`, then `ks_helpers.py check`. It must show no duplicate n and no items with missing data.
2. Publish with `mcp__claude-artifacts__publish_files`:
   - slug: `1ea7a9ae-072d-40be-b35c-427dd8537c69`
   - base_version: the version from step 0
   - shared_live: `public`
   - artifact_title: `Sarawak 拍賣屋總表`
   - mode: `patch`
   - files: `index.html` and `data.json` from `/home/claude/web/`
   - On a version conflict: fetch the latest version and files again, redo this run's changes, and publish again.
3. Even with no new items, still update the date and publish.

## 5. Report (Traditional Chinese, via SendUserMessage)
Format:
- First line: `📋 {日期} {時段} 更新完成：新增 X 間｜移到過期 Y 間｜現有 Z 間`
- **新增**: one line each: area, property, reserve, auction date, source.
- **過期結果**: one line each with the result.
- **改動**: items whose date or reserve changed.
- **9 個網站狀態**: list only problems (failed to open, no response, layout changed). If all fine, write「9 個網站都正常」.
- **要 KS 決定的事**: omit this section if there is nothing.

End with the page link: https://kslelongswk.netlify.app
