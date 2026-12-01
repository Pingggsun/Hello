# PayBO 活動 Sales Pitch（繁體中文）

用於我們在泰國舉辦的活動現場交流。費率與費用依 PayBO Factsheet（2026-09-17）。英文版講稿見 `sales_pitch_event_en.md`，內容對應。

---

## 0. 活動前自查（內部，不給客戶看）

我還不知道活動名稱、日期、場地、形式和預期來賓。這份講稿用通用的活動交流情境寫，你告訴我後我可以把活動資訊放進一頁圖和講稿。

**CRM 裡 2026/11/30 發過活動邀約的線索**（我不知道哪些會出席，以下是 CRM 記錄的重點）：

| 線索 | CRM 記錄的重點 | 現場可跟進 |
|---|---|---|
| PB 9021 PayBO x Web3 | 9 月對 UPI Intent gateway 與完整 PayBO 都有興趣 | 問進度，demo 完整 PayBO |
| PB 9018 PayBO x Arjun In | 評估白牌 PayBO，9 月問過軟體、銀行通道、MID、P2P | 白牌方案與 P2P 能力 |
| PB 9017 PayBO x 7StarsWin | 9 月要原生 BDT 自動化 | 確認 BDT 銀行自動化可行性（出發前問 IT） |
| PB 9006 PayBO x Memoyo | 曾分享自動化銀行清單、討論 GPay | 確認 GPay / 銀行自動化需求是否還在 |
| PB 9025 PayBO x Paysafe | 還在比價，找可合作市場 | 問優先市場與差距 |
| PB 9005 Pragmatic Payment | 對方提 CNY UnionPay，我方問 KRW 是否恢復 | 確認兩市場可用性（出發前問內部） |
| PB 9014 PayBO x Ripayglobal | 只有我方活動邀約，對方角色未確認 | 問對方是採購方、通道方還是其他 |
| C 9013 PayBO x ValuePay | 11 月邀約會面，合作待確認 | 確認是否出席 |
| PB 9010 PayBO x Alan | 說明過白牌可客製，邀約活動 | 確認具體客製需求 |
| PB 9015 PayBO x Tatapay | 只看到活動邀約 | 確認角色與需求 |

**出發前請確認**
- 銀行自動化：筆記只確認印度銀行最快 1–2 天，其他幣別約 2 週探索。客戶問到 BDT、THB 等，先說「我跟 IT 確認」，不要當場承諾。
- 未列費率的走廊（Open Banking / Orchestration 只列 INR、MMK、IDR）：說「依專案報價」。
- Factsheet 的量級距沒標單位與週期，我暫當「月交易量」；「150 / 50 per line」沒說明兩個數字各代表什麼。客戶問起請先確認再回答。
- Notion 的 THB Rate Card 是 RubikPay 的，不是 PayBO，不要混用。

---

## 1. 開場（10 秒）

「PayBO 是給支付業者的白牌與支付編排平台。直連銀行、多 PSP 路由，或做成你自己品牌的平台，幾天內上線。」

## 2. 先問三個問題（快速分類）

1. 「你們是 PSP、商戶／平台，還是通道／銀行夥伴？」
2. 「主要做哪些市場或幣別？」
3. 「現在最痛的是對帳、通道，還是技術支援？」

依答案選主打：

| 對方是 | 主打 |
|---|---|
| 新 PSP、想要自己品牌 | 白牌：Logo、網域、子帳號，數天上線 |
| 已有通道的 PSP | 銀行自動化與 Orchestration：自動對帳、多 PSP 路由 |
| 通道或銀行夥伴 | 接入 PayBO 的 PSP 生態；我們整合代收代付 API，通常 1–2 週 |
| 平台或商戶 | 一處管理代收與代付，H2H 或託管支付頁 |

## 3. 30 秒版本

「做支付最常見的痛點是人工對帳、通道串接慢、出問題找不到人。
PayBO 的機器人自動登入銀行、抓對帳單、比對入帳並標記成功；商戶用 H2H 或託管支付頁串接；後台掛你的 Logo 與子帳號；IT 團隊協助商戶串接、銀行機器人排障與交易核對。
入駐最長 3 個工作天。」

## 4. 2 分鐘版本

| 步驟 | 講法 |
|---|---|
| 自動化 | 「機器人登入、抓對帳單、比對異動、寫入並標記成功；登入失敗或觸及限額會停機並用 Telegram 通知。」 |
| 三種起步 | 「Open Banking 直連銀行；Orchestration 路由多家 PSP；白牌是完整自有品牌平台。」 |
| 串接 | 「H2H 完全掌控收銀台；Combined 是託管支付頁加 H2H。JSON、Token 安全、即時回呼、餘額查詢。」 |
| 安全 | 「存取銀行一律走代理避免帳戶被封；你和商戶都能開 2FA；帳戶層級權限。」 |
| 客製化 | 「Logo、主題、子帳號、報表欄位，每個商戶可指定收款帳戶。」 |
| 覆蓋 | 「11 個走廊：印度、孟加拉、巴基斯坦、日本、韓國、柬埔寨、馬來西亞、泰國、越南、緬甸、印尼。」 |
| 收尾 | 「這週約 30 分鐘 demo？我會依你的量準備報價。」 |

## 5. 費率速查（USD）

| 產品 | 走廊 | < 1M | 1–2M | > 2M |
|---|---|---|---|---|
| Open Banking | INR | 0.80% | 0.72% | 0.65% |
| | MMK | 0.60% | 0.54% | 0.48% |
| | IDR | 0.40% | 0.36% | 0.32% |
| | Payout | 0.10% | 0.10% | 0.10% |
| Orchestration | INR / MMK / IDR | 0.40% | 0.30% | 0.20% |
| 白牌 | 所有走廊 | 通道費率 + 0.15–0.25% PayBO 加價 | | |

- Setup：2,000（Open Banking / Orchestration）；6,000–8,000（白牌）
- 最低服務費：5,000 / 月
- 通道 / 帳戶維護：150 / 50 per line
- 支援：Priority 24/7 2,000 / 月；白牌專屬工程師 4,500–5,000 / 月；白牌含標準支援；白牌前 2 條通道免費

被問到上表沒有的走廊（如 THB、BDT、PKR 的 Open Banking / Orchestration）：「依專案報價，給我量與支付方式，24 小時內回覆。」

## 6. 常見異議

| 異議 | 回應 |
|---|---|
| 「我們已經有系統了」 | 「可以只從 Orchestration 或銀行自動化切入，不用整套替換。」 |
| 「銀行自動化安全嗎？」 | 「存取銀行強制走代理，有 2FA 和帳戶權限；機器人有問題會停機並通知。」 |
| 「你們支援〔某銀行／市場〕嗎？」 | 「告訴我銀行和市場。做過的銀行最快 1–2 個工作天；新幣別約 2 週探索。我跟 IT 確認後回覆。」 |
| 「多快能上線？」 | 「入駐最長 3 個工作天；商戶串接看各商戶，有的要 1 個月以上。」 |
| 「最低費用太高」 | 「5,000 / 月涵蓋平台、機器人監控與支援；量超過 2M，Open Banking INR 降到 0.65%，Orchestration 降到 0.20%。」 |

## 7. 交流後

現場記下：姓名、公司、角色（PSP／商戶／通道）、市場與幣別、預估月量、最大痛點、下一步。

**會後訊息（24 小時內，Telegram 或 Email）**：

> Hi [Name], great meeting you at our event. PayBO offers Open Banking, Orchestration and White-label options with onboarding in up to 3 working days. Could you share your target markets, payment methods and expected monthly volume? I'll send a quote and demo slots. Factsheet attached. paybo.io/pricing
