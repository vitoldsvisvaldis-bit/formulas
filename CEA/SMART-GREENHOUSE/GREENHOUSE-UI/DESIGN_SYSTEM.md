# Golden Greens Design System v2.0

## 1. SPACING (4pt Base Grid)

```
--spacing-xs: 4px     (2×)   — микро отступы
--spacing-sm: 8px     (4×)   — малые отступы
--spacing-md: 16px    (8×)   — средние отступы
--spacing-lg: 24px    (12×)  — большие отступы
--spacing-xl: 32px    (16×)  — XL отступы
--spacing-2xl: 48px   (24×)  — XXL отступы
--spacing-3xl: 64px   (32×)  — XXXL отступы
```

**Правила:**
- Padding контейнеров: --spacing-2xl (48px) на desktop, --spacing-lg (24px) на mobile
- Gap между элементами в сетке: --spacing-md (16px)
- Gap между блоками: --spacing-lg (24px)
- Margin bottom для заголовков: --spacing-md (16px)

---

## 2. ТИПОГРАФИКА (3-уровневая иерархия)

### Семейства
- **Заголовки**: Syne (700, 800)
- **Основной текст**: DM Sans (400, 500, 600)
- **Моно (для кода)**: DM Mono (400, 500)

### Размеры

| Уровень | Размер | Вес | Строка | Использование |
|---------|--------|-----|--------|----------------|
| H1 | 48px | 800 | 1.0 | Заголовок страницы (редко) |
| H2 | 36px | 800 | 1.1 | Заголовок раздела |
| H3 | 24px | 700 | 1.2 | Подзаголовок |
| H4 | 18px | 700 | 1.3 | Название карточки |
| Label | 14px | 600 | 1.4 | Название в интерфейсе |
| Body | 15px | 400 | 1.6 | Основной текст |
| Small | 13px | 400 | 1.5 | Вторичный текст |
| Tiny | 11px | 500 | 1.4 | Скидка, мета-информация |

**Правила:**
- Максимум 2 размера текста на экране (исключая H1-H4)
- Все размеры кратны 2 или 4
- Line-height всегда ≥ 1.4 (читаемость)

---

## 3. ЦВЕТОВАЯ СИСТЕМА

### Основная палитра (сохранить)
```css
--g-dark:    #08180E  (фон)
--g-deep:    #0F3D2E  (контейнеры)
--g-mid:     #1F7A63  (элементы)
--g-light:   #3D9970  (активные элементы)
--g-bright:  #6FCF97  (accent основной)
--g-neon:    #A8E6CF  (яркий accent)
--g-gold:    #C8A96E  (highlight, CTA)
--g-text:    #EDF7F0  (основной текст)
--g-muted:   #7A9E8A  (вторичный текст, borders)
```

### Семантические переменные

| Переменная | Цвет | Использование |
|------------|------|----------------|
| --bg-primary | --g-dark | Фон страницы |
| --bg-secondary | --g-deep | Фон контейнеров, карточек |
| --bg-hover | rgba(111,207,151,0.08) | Hover для элементов |
| --bg-active | rgba(111,207,151,0.15) | Active для элементов |
| --bg-disabled | rgba(111,207,151,0.03) | Disabled элементы |
| --bg-error | rgba(200,50,50,0.1) | Ошибки |
| --border-default | rgba(111,207,151,0.13) | Borders |
| --border-hover | rgba(111,207,151,0.25) | Hover borders |
| --border-active | rgba(111,207,151,0.4) | Active borders |
| --text-primary | --g-text | Основной текст |
| --text-secondary | --g-muted | Вторичный текст |
| --text-disabled | rgba(122,158,138,0.5) | Disabled текст |
| --accent-primary | --g-bright | Primary action |
| --accent-secondary | --g-light | Secondary action |
| --accent-gold | --g-gold | Special highlight |
| --cta-bg | linear-gradient(135deg, var(--g-light), var(--g-bright)) | CTA кнопки |

---

## 4. КОМПОНЕНТЫ: СОСТОЯНИЯ

### Кнопки

**Primary Button (CTA)**
```
Normal:   bg=--cta-bg, text=#071510, px=16px, py=12px, border-radius=8px, font-size=14px, font-weight=700
Hover:    transform=translateY(-1px), box-shadow=0 8px 24px rgba(111,207,151,0.35)
Active:   transform=translateY(0), box-shadow=0 4px 12px rgba(111,207,151,0.25)
Disabled: opacity=0.5, cursor=not-allowed, transform=none, box-shadow=none
Loading:  spinner + text=none (или "...")
```

**Secondary Button (Outline)**
```
Normal:   bg=transparent, border=2px --g-bright, text=--g-bright, px=14px, py=10px, border-radius=8px
Hover:    bg=--g-bright, text=#071510
Active:   bg=--g-bright, text=#071510, box-shadow=0 4px 12px rgba(111,207,151,0.2)
Disabled: border-color=--text-disabled, text-color=--text-disabled
```

**Icon Button (Toggle)**
```
Normal:   size=32px, padding=8px, border-radius=8px, bg=transparent, color=--text-secondary
Hover:    bg=--bg-hover, color=--text-primary
Active:   bg=--bg-active, color=--accent-primary, border=1px --border-active
```

### Cards

**Product Card**
```
Structure:
  - Badge (line name)
  - Title (h4)
  - Description (small)
  - Footer: [Price] [Add Button]

Styling:
  - bg = --bg-secondary
  - border = 1px --border-default
  - border-radius = 12px
  - padding = 16px
  - transition = all .25s

Hover:
  - border-color = --border-hover
  - transform = translateY(-3px)
  - box-shadow = 0 12px 24px rgba(0,0,0,0.4)
```

**Device/Control Card (Dashboard)**
```
Structure:
  - Header: [Icon] [Name] [Status Indicator]
  - Body: [Value/State] [Controls]
  - Footer: [Last Update] [Mode]

Styling:
  - bg = --bg-secondary
  - border = 1px --border-default
  - border-radius = 10px
  - padding = 12px
  - min-height = 120px
  - grid layout

Hover:
  - border-color = --border-active
```

### Inputs & Selects

```
Text Input:
  - height = 36px
  - padding = 8px 12px
  - bg = rgba(0,0,0,0.3)
  - border = 1px --border-default
  - border-radius = 8px
  - focus: border = 1px --border-active, outline = none

Select:
  - height = 36px
  - padding = 8px 12px
  - same as input

Toggle:
  - width = 44px
  - height = 24px
  - border-radius = 12px
  - bg-off = --bg-disabled
  - bg-on = --accent-primary
  - transition = all .2s
```

### Badges & Pills

```
Product Line Badge:
  - padding = 4px 10px
  - border-radius = 100px
  - bg = rgba(111,207,151,0.1)
  - color = --accent-primary
  - font-size = 10px
  - font-weight = 600

Status Badge:
  - padding = 4px 8px
  - border-radius = 6px
  - bg (depends on status)
  - color = white

Filter Pill:
  - padding = 6px 12px
  - border-radius = 100px
  - bg = transparent
  - border = 1px --border-default
  - color = --text-secondary
  - hover: border = --border-hover, color = --text-primary
  - active: bg = --bg-active, border = --border-active, color = --accent-primary
```

### Modals & Overlays

```
Modal:
  - max-width = 500px
  - bg = --bg-secondary
  - border = 1px --border-default
  - border-radius = 12px
  - padding = 24px
  - box-shadow = 0 20px 60px rgba(0,0,0,0.5)

Overlay:
  - bg = rgba(0,0,0,0.6)
  - backdrop-filter = blur(4px)
  - z-index = 50
```

---

## 5. МАКЕТЫ (Layouts)

### Desktop (1200px+)
- Основной контейнер: max-width = 1200px
- Side padding: --spacing-2xl (48px)
- Grid для товаров: repeat(auto-fill, minmax(280px, 1fr)), gap=16px

### Tablet (768px – 1199px)
- max-width = 100%
- Side padding: --spacing-lg (24px)
- Grid для товаров: repeat(auto-fill, minmax(220px, 1fr))

### Mobile (< 768px)
- Side padding: --spacing-md (16px)
- Grid для товаров: repeat(auto-fill, minmax(140px, 1fr))
- Collapse nav, drawer for cart

---

## 6. АНИМАЦИИ

**Принцип: минимум, функционально обоснованные**

| Анимация | Duration | Easing | Использование |
|----------|----------|--------|----------------|
| Hover (hover state) | 200ms | ease-out | hover на cards, buttons |
| Transition (page change) | 300ms | ease-in-out | page navigation |
| Slide (drawer) | 250ms | ease-out | cart drawer, modals |
| Fade (toast) | 150ms | ease-out | notifications |
| Spin (loading) | 1s | linear | loaders |

**Правило:** Убрать пульсирующие элементы, лишние bounce-эффекты.

---

## 7. СОСТОЯНИЯ ЭЛЕМЕНТОВ

### Loading
```
- Spinner (SVG или CSS)
- Text изменяется на "..."
- Disabled = true для всех интерактивных элементов
- Duration < 2s (если дольше — показать отмену)
```

### Error
```
- Border цвет = красный (#E74C3C или rgba(200,50,50,1))
- Icon = ✗ красный
- Text ниже = "--text-error"
- Duration = 3–5s (или manual close)
```

### Empty State
```
- Centered container
- Icon (размер 48px, мuted color)
- Title (small)
- Subtitle (tiny, text-secondary)
- Optional CTA button
```

### Success
```
- Toast с зелёным border
- Icon = ✓ или ✓ green
- Text = "message"
- Duration = 2s auto-close
```

---

## 8. ДОСТУПНОСТЬ

- **Color contrast**: WCAG AA (минимум 4.5:1 для текста)
- **Focus indicators**: Visible outline, 2px, --accent-primary
- **Keyboard nav**: Tab order logical, Enter на buttons
- **ARIA labels**: Все интерактивные элементы должны иметь aria-label
- **Semantic HTML**: <button>, <nav>, <main>, <section>

---

## 9. ПРОИЗВОДИТЕЛЬНОСТЬ

- **CSS-in-JS только для состояний**: Основное в CSS
- **Animations**: GPU-accelerated (transform, opacity)
- **Images**: Оптимизированы, WebP где возможно
- **Lazy loading**: Картинки товаров грузятся по мере скролла
- **Bundle size**: &lt; 50KB (CSS + JS)

