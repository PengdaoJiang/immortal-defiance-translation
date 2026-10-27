# 四個已接受 N0 候選的中文 N1 生產稿

日期：2026-10-03。完整交付：伉俪、心旷神恬、有所为有所不为、君子不立危墙之下四項，均為 B 級。階段為 M2／N1；本稿狀態為待獨立中文反審與第三任務裁定的生產提案，不是 accepted。穩定 item、claim、source、receipt ID 均不分配。新生產身份只由宿主本次 thread.started 的真實 UUID 綁定；本稿不填 owner、環境繼承 ID 或舊稿 /root 作新署名。

本稿及 producer.json 可一起交核；JSON 保留候選原值、精確指針、來源候選、逐條 claim 候選、詞形召回、原文及實讀段鎖。JSON 對本文的 bytes／SHA256 另作鎖定。全部判斷只涉及中文；無英文候選、無《仙逆》外部見證或平台資料。未改正式表、源、patch、receipt、代碼或任何舊鎖稿。

## 輸入責任與實際讀界

現行 critical SHA256 是 `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46`；paragraphs.jsonl SHA256 是 `11C2D4AC49306A2A6BD43838D88DB741D9DFB4E6C5B6F540377870FC3090E75C`，實測一致。原文均讀該 manifest 的 zh_critical；source_line 為底本坐標，段落 critical_sha256 為段文字鎖，不冒充整本哈希。未使用 TP 固定研究快照。

已讀根 AGENTS.md、現行 nomenclature-research.md 的階段／責任邊界及完整 N1、schema 的中文來源和欄位契約。指定 producer.json 只消費 /payload/new_candidate_proposals 四條及其原值；指定 adjudication.md 全文實讀，SHA 與短任務一致。另讀 amendment.producer.json 的兩個 field_updates 指針，確認都落在 983 N0 exclusions 及其差分鏡像，不改四候選。其他舊鏈件只驗 bytes／hash，未宣稱重讀其全部論證。原作者、反審、裁定及 /root 歷史責任原樣保留；本次新增的是四項文化研究，沒有倒簽舊 N0 或改寫舊接受狀態。

四候選原数组 C 為 `BCCFCDB9C5B757729B0047CC3C4C0EFFE61EF7AD6BE538C4279EAB1A78E8FC4C`。C 為 UTF-8 JSON、ensure_ascii=False、sort_keys=True、緊湊分隔、無末尾換行的 SHA256，大寫；不是正式治理 subject。

| 舊候選鍵 | 原 JSON 指針 | 候選完整原物件 C |
| --- | --- | --- |
| R3985-C-KANGLI | /payload/new_candidate_proposals/0 | `30B617C42134070C92527F279B762AC002D6A5E44764FD3FD4D8C60CE6D8766C` |
| R3985-C-XINKUANG | /payload/new_candidate_proposals/1 | `A64C88A8A47A2D6EC32DEBF25D818FB3C0F05BF64E5164DB58F9D92D15269452` |
| R3985-C-YOUSUOWEI | /payload/new_candidate_proposals/2 | `FE49535F543C62B829C4A9A01620E6F4FFA1CB3ED010608746CC792326273186` |
| R3985-C-WEIQIANG | /payload/new_candidate_proposals/3 | `DDEDF96DCF955959090EE70E32AB15D0FF9F24BAA891368839AAC7C00D35E6B6` |

小說實際逐段閱讀 **82 個唯一段**：548P19–30、984P7–32、985P1–5；1038P44–48、1081P41–45、1096P46–50、1099P28–32、1106P7–11／P42–46；另讀22P5、647P45、1038P13、1172P51、1484P17、1726P21，以及擴檢誤命中的122P7、1183P14、1471P42。未重做三章完整 N0，未讀角色完整人生。按源序取 {paragraph_id,source_line,critical_sha256} 的82段 C 是 `8048AAF906929DBAD018750AD93AF966E730DF01F140F40838F9217D36B7D8A6`。

全書 manifest 作詞形召回，不折算成全書文學閱讀。精確及繁簡同族檢索涵蓋伉俪／伉儷、心旷神／心曠神、有所为／有所為、有所不为／有所不為、危墙／危牆、岩墙／巖牆；18命中段全部核讀。擴檢伉與俪間隔、心旷詞幹、有所與为的短間隔及君子／知命者到牆的短跨度，又讀3個新增命中：有所防范、所有成为、有所犹豫，为普通語法或跨詞界誤命中，均不屬兩格言。這是四項及相關詞族召回，不能當全書未知漏形不存在的證明。

| 詞形 | 命中段／次 | 全部實際錨 |
| --- | ---: | --- |
| 伉俪 | 7／7 | 984P30；1038P46；1081P43；1096P48；1099P30；1106P9、P44 |
| 心旷神恬 | 1／1 | 984P12 |
| 有所为有所不为 | 2／2 | 548P24；985P1 |
| 君子不立危墙之下 | 2／2 | 548P25；985P2 |
| 心旷神怡（參照詞族） | 5／5 | 22P5；1038P13；1172P51；1484P17；1726P21 |
| 心旷神愉（參照詞族） | 1／1 | 647P45 |

## 伉俪 — R3985-C-KANGLI

**有效中文結論：文雅的夫婦／相伴配偶關係詞。** 本場以王巍、胡娟的相守親愛，使冷清仙府有了溫暖；不能只留下「兩名修士」「同伴」，也不能借古義添嫡庶制度。首錨 SU-000984-P0030（source_line 61917；段 SHA `7DBA9C5B708B21F26EFC2C8964CA9C7F98B3BA24E97EC5CFABA1C624D309AE1D`）寫「伉俪之情」，P31才點出雲仙道侶、王巍和胡娟。關係詞不切成一個人的姓名或稱號；俪／儷屬繁簡對照。

中文文化依據：權威辭書把伉儷分作古代嫡妻專稱與夫婦尊稱兩義，並分引《左傳·昭公二年》與《晉書·孫楚傳》等書證。這可交代古今義差和文雅語域，不等於小說採用古代正妻資格。構件「伉」有配偶及匹敵義，「儷」有配偶、成雙義；本書用的是詞彙化的夫婦關係，不能由相匹構件推論二人修為相等、平等制度或特定婚禮。[伉儷條](https://dict.revised.moe.edu.tw/dictView.jsp?ID=77623&la=0&powerMode=0)、[伉條](https://dict.revised.moe.edu.tw/dictView.jsp?ID=4556&word=%3D%E4%BC%89)、[儷條](https://dict.revised.moe.edu.tw/dictView.jsp?ID=3501&word=%3D%E5%84%B7)；來源 S-KANGLI／S-KANG／S-LI，均訪問2026-10-03。歷史書證是辭書轉引，不偽稱本次實讀古籍全篇。

全部七用例顯示語域不能硬限為尊稱他人：1038P46承接P45胡娟說話，1096P48明署王巍，1099P30原文明寫「他二人說著」，均有「我伉俪二人」；1081P43是原文只稱「男子」的內心暗歎，本次不憑衣著追加確定姓名。984P30、1106P44是敘述關係與幸福；1106P9的「昔日愛徒伉俪」在青霖話語引號外，是敘述措辭，不是青霖直接稱呼。七處關係路線承接已接受 N0；此次把實際聲源限制寫明，不另建傳記。

下游限制：保留夫婦的親愛、相守和文雅色彩；自稱時不得加敬稱他人的語用。不得把全書「道侶」自動等同婚姻配偶，亦不由伉俪強加戶籍婚姻、婚禮、嫡妻或特定修煉制度。首場P30不提前添P31才明說的姓名。置信度：本地關係義與詞語語域高；作者是否沿某一古籍用詞，未證且不需要證明。無新 M1 提案。

## 心旷神恬 — R3985-C-XINKUANG

**有效中文結論：已有漢語成語詞族中的恬形，描述心胸舒展、心神安適而怡悅；保留恬，不改怡。** SU-000984-P0012（source_line 61899；段 SHA `36CA14F38E42DC1813468EEEFC1FFEB68E5112A00925D9BA61DFE30E905B653F`）說草原淡香含奇異力量，「讓這四周一切妖靈之人聞到，便會心曠神恬」。構詞為心—曠、神—恬的並列狀態述語；神在此指心神精神，不是神祇，曠不是空無思想。

權威辭書獨立收「心曠神恬」，轉引《孤本元明雜劇·三化邯鄲》第二折「靠著呵！心曠神恬」，又指向「心曠神怡」。怡條反列恬、愉等形式，並引范仲淹《岳陽樓記》的怡形書證。因此既有整詞與同族關係已有中文依据，不能宣布作者生造、僅憑較熟的怡式校錯，或把恬形誤引為《岳陽樓記》原句。[心曠神恬條](https://dict.revised.moe.edu.tw/dictView.jsp?ID=108750&la=0&powerMode=0)、[心曠神怡條](https://dict.revised.moe.edu.tw/dictView.jsp?ID=108751&la=0&powerMode=0)；S-XINKUANG／S-YI，訪問2026-10-03。雜劇、岳陽樓書證是權威辭書轉引，不聲稱已實讀全篇或最早見證。

恬字的安適、安靜義適合本段；同一辭書也有淡泊／淡漠義，不能跨義硬套。此處安寧與怡悅可以並存，恬字宜保留安適氣息，不為突出恬而抹掉同族的舒暢愉悅。[恬條](https://dict.revised.moe.edu.tw/dictView.jsp?ID=2718&word=%3D%E6%81%AC)；S-TIAN，訪問2026-10-03。

本書五處怡形和647P45的愉形均已核讀，多由清香、仙氣、芳香引出舒暢，1484P17則由仙音引起；它們支持共用感受語義，而不是全部香氣共享一種神通。984P13魂幡受抑、魂魄消散是接續的現象，不能從恬字推成使人失去意志、滅魂、悟道或宗教證境。保留P12的作用條件：此地四周的妖靈之人聞到香氣。原文未在本表達中命名異香或術法，亦未說一切生靈皆受益。

置信度：字形可通、既有整詞和本地感受義高；直接借用某劇或某文、香氣機制未證。本項文化／語义研究完成到可定名需要的程度，待獨立反審；沒有當下影響詞義的真實源疑，不提出恬→怡的 M1 修改。

## 有所为有所不为 — R3985-C-YOUSUOWEI

**有效中文結論：有所選擇的行事格言，在本場先提出取捨問題，再落到王林即使有風險也必須救人的選擇。** 首錨 SU-000548-P0024（source_line 35342；段 SHA `2C7F91BB2E326F1E7E8FCF5AB97FD2CD1077DCCD2394C1403D2F2DB39170AD9C`）；985P1原樣復述。二段文字相同並不使源 ID 可合併，985仍保留自己的穩定錨。

經典近句是《孟子·離婁下》第八章「人有不為也，而後可以有為」；朱熹《孟子集注卷八》引程子釋為知所擇、能有所不為才可以有所為。經文具有不為→有為的先後條件，本書則用兩個「有所」並列為／不為，無「人」「也」「而後可以」。可說有儒家取捨背景與近義聯繫，不能把本書逐字形式標成孟子原句，也不以「無為」二字把它變成道家無為術語。[孟子第八章](https://zh.wikisource.org/zh-hans/孟子/離婁下#8)、[朱熹卷八](https://zh.wikisource.org/zh-hant/四書章句集註/孟子集注卷八)；S-MENG-LI／S-ZHU-LI，訪問2026-10-03。經、注分開，電子轉錄的經文已互核，未冒稱影印校勘本。

本書確切形式也有獨立的現代漢語見證：徐文秀《可為·可不為·不可為》在引用孟子經句後另用「世上之事，當有所為有所不為」，討論選擇與條件。這足以說明該並列形式作通行轉述／格言使用，並不建立原作者的借用路徑或最早年代。[國家體育總局所載文章](https://www.sport.gov.cn/n4/n264/n270/n272/c779524/content.html)；S-MODERN-YOU，訪問2026-10-03。

本地声源是548王林内心权衡（P23内心暗叹、P28心念已定），985作为其旧话回忆复述，不能升成旁白普遍法则。P24说「本应」避祸，P25说不值，P26有「但」，P28反问若不救十三求的是什么道。因而有所为不是只图利益的算计，有所不为也不是他已决定弃人不救。下游需保存「一些事为了执念必须做」的个人决断与两面取舍；不套绝对善恶判定，也不创造宗门戒律或命名学说。

置信度：本地取捨／救人轉折、經文差異和現代並列形式高；本書直接承襲孟子或特定轉述的路徑未證。無新 M1 提案；不因接續的聲音呼應擴成完整人生動機研究。

## 君子不立危墙之下 — R3985-C-WEIQIANG

**有效中文結論：以將倒的牆作避險譬喻的格言；本場把它擺在「不值涉險」的一面，隨即由王林以無愧於心和執念作轉折。** 首錨 SU-000548-P0025（source_line 35343；段 SHA `C8681E7FDE90D53DF6EBF807DFD0783AF54BC78CD9E11E6DFCA4CFC694572C9C`）；985P2原樣復述。原文是「有言君子不立危墙之下，这一点，是为不值！」，不得把危墙替換成岩牆來遷就典源。

經典近句為《孟子·盡心上》第二章「是故知命者，不立乎巖牆之下」，在順受正命、盡其道與非正命的語境中。朱熹卷十三釋巖牆為將覆之牆，說明不處危地自取覆壓之禍。故其文化背景不是只有「高大的石頭牆」，更不是「知道命運便任意涉險」。[孟子第二章](https://zh.wikisource.org/zh-hans/孟子/盡心上#2)、[朱熹卷十三](https://zh.wikisource.org/wiki/四書章句集註/孟子集注卷十三)；S-MENG-JIN／S-ZHU-JIN，訪問2026-10-03。這是中國儒家經句及傳統注解的近義依據，不是本書整句的逐字原典。

本書把知命者換作君子、刪乎、用危墙直說風險；現代獨立見證賈庸《民生觀：幹部別站到輿論危牆下》確用「君子不立危墙之下」，且把危墙比喻為輿論風險。[人民日報／人民網文章](http://cpc.people.com.cn/pinglun/n/2015/0319/c78779-26719474.html)；S-MODERN-WEI，訪問2026-10-03。可確認它有後世通行格言形式；本文的「老話」不是早期年代證據，未確證原作所採取的傳承路線，更不把這一形式倒署孔子。

548P24的風險是闖宮、得罪妖將及天妖郡，並無一堵現場倒牆；P26「我並非君子，也非小人」以及P28仍救人的決斷，限制了P25的格言功能。此處君子是引語中理想行事者／君子範型，不是貴族爵位，也不是王林被旁白正式評為君子。下游保留牆的譬喻和俗諺感，不能把角色對格言的超越壓成無條件逃避危險，亦不能宣告作者否定整個儒家倫理。

置信度：避險比喻、本書用字與孟子差別、現代確切形式高；整句最早出現與作者借用未證，不作完成阻塞。無新 M1 提案。

## 來源與候選後繼

全部來源訪問日為2026-10-03；下表鍵只在本稿／JSON內綁定，主任務若採用須按現行登記契約分配正式 ID。網頁字典只採中文義項；檢索偶見的英文介面／外語詞條未用作證據，不形成 N2。未進入小說見證站或平台。中國哲學書電子化計劃的兩章頁正文取用失敗，未把失敗頁列為有效來源；改以可實讀的中文原典電子轉錄、朱熹注解及權威辞書核定需要的差異。

| 候選來源鍵 | URL／來源 | 具體定位 |
| --- | --- | --- |
| S-KANGLI | [教育部《重編國語辭典修訂本》伉儷](https://dict.revised.moe.edu.tw/dictView.jsp?ID=77623&la=0&powerMode=0) | 伉儷，義1、義2及所引書證 |
| S-KANG | [教育部《重編國語辭典修訂本》伉](https://dict.revised.moe.edu.tw/dictView.jsp?ID=4556&word=%3D%E4%BC%89) | 伉，名義1、動義1 |
| S-LI | [教育部《重編國語辭典修訂本》儷](https://dict.revised.moe.edu.tw/dictView.jsp?ID=3501&word=%3D%E5%84%B7) | 儷，名義、形義1 |
| S-XINKUANG | [教育部《重編國語辭典修訂本》心曠神恬](https://dict.revised.moe.edu.tw/dictView.jsp?ID=108750&la=0&powerMode=0) | 心曠神恬；所引《孤本元明雜劇·三化邯鄲》第二折 |
| S-TIAN | [教育部《重編國語辭典修訂本》恬](https://dict.revised.moe.edu.tw/dictView.jsp?ID=2718&word=%3D%E6%81%AC) | 恬，形義1、2、3及動義 |
| S-YI | [教育部《重編國語辭典修訂本》心曠神怡](https://dict.revised.moe.edu.tw/dictView.jsp?ID=108751&la=0&powerMode=0) | 心曠神怡；所引范仲淹《岳陽樓記》及也作項 |
| S-MENG-LI | [《孟子·離婁下》第八章](https://zh.wikisource.org/zh-hans/孟子/離婁下#8) | 第八章；電子頁所示版本oldid=2636994 |
| S-ZHU-LI | [朱熹《四書章句集註·孟子集注卷八》](https://zh.wikisource.org/zh-hant/四書章句集註/孟子集注卷八) | 離婁章句下第八章，經文及引程子注 |
| S-MODERN-YOU | [徐文秀《可為·可不為·不可為》](https://www.sport.gov.cn/n4/n264/n270/n272/c779524/content.html) | 2016-12-08，正文可不為之事段 |
| S-MENG-JIN | [《孟子·盡心上》第二章](https://zh.wikisource.org/zh-hans/孟子/盡心上#2) | 第二章，莫非命也至非正命也 |
| S-ZHU-JIN | [朱熹《四書章句集註·孟子集注卷十三》](https://zh.wikisource.org/wiki/四書章句集註/孟子集注卷十三) | 盡心章句上第二章；經文及巖牆注；電子頁oldid=1555423 |
| S-MODERN-WEI | [賈庸《民生觀：幹部別站到輿論危牆下》](http://cpc.people.com.cn/pinglun/n/2015/0319/c78779-26719474.html) | 《人民日報》2015-03-18第13版，末段；網頁2015-03-19轉載 |

producer.json 中逐項保留原 item_record_without_stable_id，另提議 research_status=zh-researching 的後繼行，不把 N1 生產完成寫成 zh-reviewed 或 approved。各 claim 的 claim_id／item_id／evidence_receipt_id 不代配，status=proposed，透過 item_proposal_key 及 source_candidate_key／SRC-LOCAL-CRITICAL 連接；至少各有一條本地 actual novel use 主張。新增來源數和召回次數都不是驗收充分性判據。本稿未借 no-upstream-after-search 或 local-authorial-recombination 免去 B 級文化研究，也未創建另一驗收層。

### 輸入鎖：全文 bytes／SHA256

| 根目錄相對路徑 | bytes | SHA256 |
| --- | ---: | --- |
| data/nomenclature/discovery/r1-20260920-return-three-n0-rework.producer.md | 9352 | `350ECCFD7059C2AF6549CF6FC5E1CE4F98278AA36280E9220A5860B3FA92DF5B` |
| data/nomenclature/discovery/r1-20260920-return-three-n0-rework.producer.json | 54736 | `36976923C124851DA29DEDCBDCD9F231C30D83C250996B92DBE091DC52A57695` |
| data/nomenclature/discovery/r1-20260920-return-three-n0-rework.counter-review.md | 15677 | `E7C544F47BB42DF6A9B979311D7B30FEF4A2CAECA9FF54EB5BF146E1FAF9BCA3` |
| data/nomenclature/discovery/r1-20260920-return-three-n0-rework.amendment.producer.md | 2298 | `B5AD95420EC16B94A921A7D8677FF85A9D65CDBAA27CB64D0C2FB20E925765B7` |
| data/nomenclature/discovery/r1-20260920-return-three-n0-rework.amendment.producer.json | 6264 | `D84BE2FBE863672B1B96B6D40B99A6C270DCBB731FC9300C7ED4F39DC775A6FC` |
| data/nomenclature/discovery/r1-20260920-return-three-n0-rework.amendment.counter-review.md | 4299 | `C81048996AB2024DDB403BD15FF9DFDE3DB6327F9CAC20F4F371B3C9215EAF2D` |
| data/nomenclature/discovery/r1-20260920-return-three-n0-rework.adjudication.md | 13399 | `2BD795E557200FD55567F55214237BE39B3AFBADE7876D2611C4D9C3BAE4451A` |
| build/zh-critical.txt | 20375175 | `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46` |
| build/manifests/paragraphs.jsonl | 80834594 | `11C2D4AC49306A2A6BD43838D88DB741D9DFB4E6C5B6F540377870FC3090E75C` |
| AGENTS.md | 9127 | `A2C49E39135EC5F65C536714967CA769173ACF23A29B653741C13F3318C834EE` |
| docs/workflow/nomenclature-research.md | 22898 | `E95E741AD64A3D3F6789B28B891D63113BEBC56E043B72C2CEDC9485FD60E274` |
| data/nomenclature/schema.md | 21960 | `3986359D71B47A58E52297E5F009717E61EA768500C394F596AB7B24280C0AC6` |

完整四項已交文化依據、本地義與限制。作者直接借用、最早出現與不影響詞義的完整角色史不列作本份未完成工作。無新增真實 M1 源疑；既有源問題不被本稿改判。本生產稿冻结後停止，等待不同真實任務的反審與裁定；不派生、不裝配、不啟動 M3／M4／TP5。

