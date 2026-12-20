# UI Spec — OpmMeet-AI

สเปกของ design system ที่ implement จริงในโปรเจกต์นี้ ใช้เป็นเอกสารอ้างอิงเวลาเขียนหน้าใหม่หรือแก้ UI เดิม

- **ต้นทาง:** `DESIGN-slack.md` (Slacc design language) — เอกสารนั้นคือ "ควรเป็นอย่างไร"
- **ไฟล์นี้:** "เป็นอย่างไรจริง ๆ ในโค้ด" — class ไหนมีอยู่ ใช้ตอนไหน และจุดที่เบี่ยงจากต้นทางเพราะอะไร

เวลาสองไฟล์ขัดกัน ให้ยึดไฟล์นี้ แล้วแก้ที่ `app/static/css/modern.css`

---

## 1. โครงไฟล์

| ไฟล์ | หน้าที่ |
|---|---|
| `app/static/css/modern.css` | design system ทั้งหมด (token + component + override Bootstrap) |
| `app/templates/base.html` | nav, flash message, footer, การโหลดฟอนต์/CSS |
| `app/templates/*.html` | หน้าแต่ละหน้า ประกอบจาก class ในไฟล์นี้ |
| `app/static/js/app.js` | พฤติกรรมอย่างเดียว — **ห้ามเขียน style ลง `element.style`** |
| `app/services/pdf_service.py` | สี PDF export ต้อง sync กับ token ด้านล่าง |

**ลำดับโหลด CSS ใน `base.html`:** Bootstrap 5.3 → Bootstrap Icons 1.10 → `modern.css`
`modern.css` โหลดท้ายสุดเสมอ เพื่อให้ override Bootstrap ได้โดยไม่ต้องใช้ `!important`

---

## 2. Token

ประกาศเป็น CSS custom property ที่ `:root` ใน `modern.css`
**อย่า hard-code ค่าสีลงใน template** — เรียกผ่าน `var(--token)` หรือใช้ class ที่มีอยู่

### สี

| Token | ค่า | ใช้ตอนไหน |
|---|---|---|
| `--primary` | `#4a154b` | ปุ่ม filled, พื้น band ปิดท้าย, footer, wordmark |
| `--primary-press` | `#611f69` | สถานะ hover/active ของปุ่ม primary |
| `--primary-tint` | `#592466` | เส้นคั่นบนพื้น aubergine |
| `--on-primary` | `#ffffff` | ตัวหนังสือบนพื้น aubergine |
| `--link-blue` | `#1264a3` | ลิงก์ในเนื้อความ |
| `--link-hover` | `#3860be` | ลิงก์ตอน hover |
| `--canvas` | `#ffffff` | พื้นหลังหลัก |
| `--canvas-cream` | `#f4ede4` | band รอง, พื้น upload zone, eyebrow pill |
| `--canvas-lavender` | `#f9f0ff` | ปุ่มรอง, icon tile, badge |
| `--hairline` | `#e6e6e6` | เส้นขอบ card และเส้นคั่น 1px |
| `--ink` | `#1d1d1d` | ตัวหนังสือหลัก |
| `--ink-mute` | `#696969` | ตัวหนังสือรอง, caption |
| `--on-aubergine-mute` | `#d9bdde` | ตัวหนังสือรองบนพื้น aubergine |
| `--error` | `#cc4117` | error ในฟอร์ม, ปุ่มลบ |
| `--success` | `#007a5a` | ตัวบ่งชี้ว่าสำเร็จ |

**กฎ:** ห้ามเพิ่มสี accent ตัวที่สาม — aubergine + link blue คือทั้งหมดที่ระบบนี้มี
semantic error/success ใช้ได้เฉพาะสื่อสถานะ ไม่ใช่ใช้ตกแต่ง

### Radius

`--radius-xs` 2px · `--radius-sm` 4px (input) · `--radius-md` 8px · `--radius-lg` 12px
`--radius-xl` 16px (card) · `--radius-xxl` 48px · `--radius-pill` 90px (**ปุ่มทุกตัว**)

### Spacing

`--space-xs` 4 · `--space-sm` 8 · `--space-md` 12 · `--space-lg` 16 · `--space-xl` 20 · `--space-xxl` 24 · `--space-huge` 28
ระยะ section: 64px บนหน้า marketing / 48px บนหน้าทำงาน (upload, results, history)

### Elevation

| Token | ค่า | ใช้ตอนไหน |
|---|---|---|
| `--elev-1` | `0 5px 20px rgba(0,0,0,.1)` | action card ตอน hover |
| `--elev-2` | `0 0 32px rgba(0,0,0,.1)` | chat panel, card ตอน hover |
| `--elev-3` | `0 1px 10px rgba(0,0,0,.2)` | toast / notification |

ความลึกหลักของแบรนด์คือ **pastel-mesh gradient** ไม่ใช่เงา — ใช้ `.mesh-hero`

---

## 3. ตัวอักษร

**ฟอนต์:** Inter (display + UI) + Noto Sans Thai (glyph ไทย) โหลดจาก Google Fonts ใน `base.html`
Inter ไม่มี glyph ไทย จึง fallback ไป Noto Sans Thai อัตโนมัติ — ลำดับใน stack ห้ามสลับ

| Class | ขนาด | น้ำหนัก | ใช้ตอนไหน |
|---|---|---|---|
| `.display-xxl` | 40→64px | 700 | หัวข้อ hero หน้าแรก |
| `.display-lg` | 32→50px | 700 | หัวข้อ band ปิดท้าย, หน้า error |
| `.display-md` | 24→32px | 700 | หัวข้อหน้า (upload, results, history) |
| `.heading-lg` | 24px | 700 | หัวข้อ section |
| `.heading-md` | 22px | 600 | หัวข้อย่อย |
| `.heading-sm` | 18px | 600 | หัวข้อใน card |
| `.body-lg` / `.lead` | 18px | 400 | ย่อหน้านำ |
| `.body-strong` | 16px | 700 | เนื้อความเน้น |
| `.caption` | 14px | 400 | helper, footnote, meta |
| `.eyebrow` | 12px | 700 | ป้ายกำกับเหนือหัวข้อ (uppercase + tracking) |

ทุก display tier มี `letter-spacing: -0.012em` ตาม spec ต้นทาง

**`.eyebrow` กับภาษาไทย:** `text-transform: uppercase` ไม่มีผลกับอักษรไทย เหลือแค่ tracking
ถ้าต้องการให้ดูเป็นป้ายจริง ๆ ใช้ `.pill-cap` แทน (มีพื้นหลัง cream)

---

## 4. Component

### ปุ่ม — pill ทุกตัว ไม่มีข้อยกเว้น

| Class | หน้าตา | ใช้ตอนไหน |
|---|---|---|
| `.btn-primary` / `.btn-aubergine` | พื้น aubergine ตัวหนังสือขาว | CTA หลัก |
| `.btn-lavender` / `.btn-secondary` | พื้น lavender ตัวหนังสือเข้ม | action รองข้าง primary |
| `.btn-outline-aubergine` | เส้นขอบ aubergine 2px | action รองบนพื้นขาว |
| `.btn-outline-on-aubergine` | เส้นขอบขาว 2px | ปุ่มบนพื้น aubergine |
| `.btn-quiet` | เส้นขอบ hairline | action ลำดับสาม (ยกเลิก, ทางลัด) |
| `.btn-danger` / `.btn-outline-danger` | แดง `--error` | เฉพาะการกระทำที่ทำลายข้อมูล |

ขนาด: `.btn-sm` (10×22) · ปกติ (14×28) · `.btn-lg` (16×32)

**กฎ:**
- ห้ามลด padding ต่ำกว่า `14px 28px` — ความ "อ้วน" ของปุ่มคือเอกลักษณ์แบรนด์
- ปุ่ม filled aubergine **หนึ่งปุ่มต่อหนึ่ง viewport** (ปุ่มใน nav ไม่นับ — spec ต้นทางกำหนดให้ nav มี primary pill ได้)
- ห้ามใช้ `.btn` ใน `.input-group` ของ Bootstrap — มันจะตัด border-radius ให้มุมเป็นเหลี่ยม ใช้ `d-flex gap-2` แทน

### พื้นผิวและ card

| Class | ใช้ตอนไหน |
|---|---|
| `.surface-card` | card มาตรฐาน พื้นขาว ขอบ hairline radius 16px |
| `.surface-card-hover` | ใส่เพิ่มเพื่อให้ยกขึ้นตอน hover |
| `.card-cream` / `.card-lavender` | card เน้น ไม่มีขอบ |
| `.card-aubergine` | card กลับสี พื้น aubergine |
| `.stat-card` + `.stat-value` + `.stat-label` | ตัวเลขใหญ่สี aubergine — เน้นด้วยขนาดอย่างเดียว |
| `.meeting-card` | รายการในหน้าประวัติ |
| `.action-card` + `.action-owner` | งานที่ต้องทำ มีแถบ aubergine ด้านซ้าย 4px |

### Band — โครงหน้า

หน้าทุกหน้าประกอบจาก `<section>` ที่เป็น band เต็มความกว้าง แล้วใส่ `.container.container-brand` (max 1240px) ข้างใน
`base.html` **ไม่มี** container ครอบ `{% block content %}` — แต่ละหน้าต้องใส่เอง

| Class | พื้นหลัง |
|---|---|
| `.band` | โปร่งใส padding 64px (48px บน tablet ลงไป) |
| `.band-cream` | cream |
| `.band-lavender` | lavender |
| `.band-aubergine` | aubergine — ใช้ปิดท้ายหน้า marketing |
| `.mesh-hero` | pastel-mesh gradient (peach + lavender + dusty green) |

**กฎ:** hero ต้องคู่กับ `.mesh-hero` เสมอ — hero พื้นขาวเปล่าอ่านแล้วหลุดแบรนด์
screenshot/mockup ของตัวโปรดักต์ต้องวาง **เหนือ** gradient ไม่ใช่ใส่ไว้ใน card

### ฟอร์ม

`.form-label` · `.form-control` (radius 4px, สูงอย่างน้อย 44px) · `.form-hint`
`.segmented` — ตัวสลับโหมด input แบบ pill (ใช้กับ Bootstrap nav-pills)
`.upload-zone` — drop zone พื้น cream เส้นประ รองรับ drag-drop + คีย์บอร์ด
`.file-chip` — ชิปแสดงชื่อไฟล์ที่เลือก

**Validation:** ใช้ `.form-control.is-invalid` คู่กับ `<p class="field-error" id="...">` แล้วเปิดด้วยการเติม class `.is-shown` จาก `app.js`
**ห้ามใช้ `alert()`** — มันบล็อกหน้าและหลุดจาก visual language

### Pill / badge

`.pill-cap` (eyebrow มีพื้นหลัง) · `.badge-aubergine` · `.badge-lavender` · `.badge-cream`
`.badge-success` · `.badge-error` · `.badge-outline` · `.badge-count` · `.keyword-chip`

### Chat panel

`.chat-panel` > `.chat-panel-header` + `.chat-container` + `.chat-panel-footer`
ข้อความ: `.chat-row` (เติม `.chat-row-user` ถ้าเป็นฝั่งผู้ใช้) ครอบ `.chat-message.chat-user` หรือ `.chat-message.chat-bot`
`.chat-panel-sticky` — sticky บน desktop, กลับเป็น static ต่ำกว่า 992px
`.chat-send` — ปุ่มส่งทรงกลม 48×48

`meeting_id` ส่งผ่าน `data-meeting-id` บน `.chat-panel` ไม่ใช่ `window.meetingId`

---

## 5. Accessibility — เงื่อนไขขั้นต่ำ

- `.skip-link` เป็น element แรกใน `<body>` ชี้ไป `#main-content`
- `:focus-visible` มี outline 3px สี link-blue — **ห้ามเขียน `outline: none`**
- เมนูที่ active ต้องมี `aria-current="page"`
- ปุ่มที่มีแต่ไอคอนต้องมี `aria-label` ไอคอนประกอบต้องมี `aria-hidden="true"`
- บริเวณที่อัปเดตเองต้องมี `aria-live` (chat ใช้ `role="log"`, flash ใช้ `role="status"`)
- element ที่คลิกได้แต่ไม่ใช่ `<button>` ต้องมี `tabindex="0"` + handler ของ Enter/Space
- `prefers-reduced-motion: reduce` ปิด animation และ transform ทั้งหมด

ปุ่ม pill ผ่านเกณฑ์ touch target 48×48px อยู่แล้วจาก padding

---

## 6. Responsive

| Breakpoint | สิ่งที่เปลี่ยน |
|---|---|
| ≥ 992px | band padding 64px, nav เต็มแถว, chat panel sticky |
| < 992px | band เหลือ 48px, nav ยุบเป็น hamburger, chat panel เลิก sticky (สูง 440px) |
| < 768px | radius card 16→12px, padding ปุ่มแคบลงเป็น 14×24, chat message กว้าง 92% |

**Container:** `.container-brand` ตั้ง `max-width: 1240px` แบบไม่มี media query ซึ่ง**ทับ**ค่า max-width แบบขั้นบันไดของ Bootstrap (540/720/960/1140px) เพราะ `modern.css` โหลดทีหลังด้วย specificity เท่ากัน
ผลคือ container ไหลเต็มความกว้างจอ (ลบ gutter) จนถึงเพดาน 1240px — ไม่ได้กระโดดเป็นขั้นตาม breakpoint
ถ้าหน้าไหนต้องการพฤติกรรมขั้นบันไดของ Bootstrap ให้ใช้ `.container` เปล่า ๆ อย่าใส่ `.container-brand`

display tier ใช้ `clamp()` ย่อขนาดต่อเนื่อง ไม่ได้ใช้ media query

---

## 7. จุดที่เบี่ยงจาก `DESIGN-slack.md` โดยตั้งใจ

| หัวข้อ | spec ต้นทาง | ที่ใช้จริง | เหตุผล |
|---|---|---|---|
| line-height ของ display | 1.12 | **1.2** | ภาษาไทยซ้อนสระบนกับวรรณยุกต์บนพยัญชนะตัวเดียวกัน ที่ 1.12 ชนบรรทัดบน |
| line-height ของ body | 1.55 | **1.6** | เหตุผลเดียวกัน บวกสระล่าง |
| ฟอนต์ | Salesforce Avant Garde / Salesforce Sans | **Inter + Noto Sans Thai** | ฟอนต์ต้นทางเป็น proprietary — เอกสารระบุ Inter เป็นตัวแทน ส่วน Noto Sans Thai จำเป็นเพราะ Inter ไม่มี glyph ไทย |

negative letter-spacing ยังคงไว้ตาม spec ทุกจุด

ถ้าจะเบี่ยงเพิ่ม ให้เพิ่มแถวในตารางนี้พร้อมเหตุผล และใส่คอมเมนต์ไว้ตรงจุดนั้นใน `modern.css`

---

## 8. PDF export

`app/services/pdf_service.py` ต้องใช้สีชุดเดียวกับเว็บ:

| จุด | สี |
|---|---|
| หัวเรื่อง / หัวข้อ / หัวตาราง | `#4a154b` |
| พื้นคอลัมน์ label | `#f4ede4` |
| เส้นตาราง | `#e6e6e6` |
| แถวสลับสี | `#f9f0ff` |

**ข้อควรระวังของ ReportLab:** `TableStyle` ทำงานตามลำดับคำสั่ง — `ROWBACKGROUNDS` ที่อยู่หลัง `BACKGROUND` จะทาทับทั้งแถว ถ้าต้องการให้คอลัมน์ label มีสีพื้นของตัวเอง อย่าใส่ `ROWBACKGROUNDS` ในตารางนั้น

---

## 9. Checklist ก่อน commit งาน UI

- [ ] ไม่มีค่าสี hard-code ใน template — ใช้ class หรือ `var(--token)`
- [ ] ปุ่มทุกตัวเป็น pill และมี padding ไม่ต่ำกว่า 14×28
- [ ] filled aubergine ไม่เกินหนึ่งปุ่มต่อ viewport (ไม่นับ nav)
- [ ] ไม่มี `alert()` และไม่มีการเขียน `element.style` ใน `app.js`
- [ ] ข้อมูลจาก user ส่งเข้า JS ผ่าน `data-` attribute ไม่ใช่ interpolate ลง `onclick`
- [ ] เช็คจริงในเบราว์เซอร์ทั้ง 1400px และ 420px
- [ ] console ไม่มี error
- [ ] ข้อความไทยไม่มีสระ/วรรณยุกต์ชนบรรทัดบนในทุก heading
