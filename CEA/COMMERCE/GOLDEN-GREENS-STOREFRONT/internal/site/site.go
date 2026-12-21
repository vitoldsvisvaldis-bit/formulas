package site

import (
	"bytes"
	"embed"
	"fmt"
	"html/template"
	"io/fs"
	"log/slog"
	"net/http"
	"strings"
	"time"
)

//go:embed templates/*.html static/*
var assets embed.FS

const maxSearchLength = 120

type Category struct {
	Slug        string
	Name        string
	Description string
	Icon        string
	CountLabel  string
}

type InfoItem struct {
	Title       string
	Description string
}

type ProductSpec struct {
	Label string
	Value string
}

type ProductView struct {
	Name             string
	Slug             string
	SKU              string
	CategoryName     string
	CategorySlug     string
	ShortDescription string
	Description      string
	ImageURL         string
	Pack             string
	Price            string
	Currency         string
	Published        bool
	Purchasable      bool
	Specs            []ProductSpec
}

type PageData struct {
	Title       string
	Description string
	Path        string
	Query       string
	Kicker      string
	Lead        string
	InfoTitle   string
	InfoText    string
	Notice      string
	InfoItems   []InfoItem
	Categories  []Category
	Category    Category
	Product     *ProductView
	HasCategory bool
	HasQuery    bool
}

type Server struct {
	mux       *http.ServeMux
	templates map[string]*template.Template
	startedAt time.Time
}

var categories = []Category{
	{Slug: "agrochemistry", Name: "Агрохимия и питание", Description: "Макроэлементы, микроэлементы, соли и материалы для питания растений.", Icon: "flask", CountLabel: "Химия и питание"},
	{Slug: "laboratory", Name: "Лаборатория", Description: "Посуда, измерительные принадлежности и расходные материалы.", Icon: "lab", CountLabel: "Лабораторные материалы"},
	{Slug: "hydroponics", Name: "CEA и гидропоника", Description: "Системы выращивания, фертигация, насосы, полив и соединения.", Icon: "water", CountLabel: "Системы выращивания"},
	{Slug: "climate-light", Name: "Климат и свет", Description: "Вентиляция, управление средой, освещение и измерительное оборудование.", Icon: "sun", CountLabel: "Среда выращивания"},
	{Slug: "automation", Name: "Автоматизация", Description: "Контроллеры, сенсоры, коммуникационные компоненты и мониторинг.", Icon: "cpu", CountLabel: "Контроль и управление"},
	{Slug: "materials-tools", Name: "Материалы и инструмент", Description: "Комплектующие и инструмент для сборки и обслуживания систем.", Icon: "tools", CountLabel: "Инженерные материалы"},
	{Slug: "plants", Name: "Растения и питомник", Description: "Направление для будущего каталога растений и посадочного материала.", Icon: "sprout", CountLabel: "Растения"},
	{Slug: "organic-inputs", Name: "Органические добавки", Description: "Категория для материалов с проверенными составом и назначением.", Icon: "leaf", CountLabel: "Специализированные материалы"},
}

func New() (*Server, error) {
	base, err := template.New("base.html").Funcs(template.FuncMap{"nowYear": func() int { return time.Now().Year() }}).ParseFS(assets, "templates/base.html")
	if err != nil {
		return nil, fmt.Errorf("parse base template: %w", err)
	}

	templates := make(map[string]*template.Template)
	pages := map[string]string{
		"home": "home.html", "catalog": "catalog.html", "category": "category.html",
		"search": "search.html", "cart": "cart.html", "checkout": "checkout.html",
		"product": "product.html", "info": "info.html", "notfound": "notfound.html",
	}
	for name, file := range pages {
		cloned, cloneErr := base.Clone()
		if cloneErr != nil {
			return nil, fmt.Errorf("clone base template for %s: %w", name, cloneErr)
		}
		if _, err := cloned.ParseFS(assets, "templates/"+file); err != nil {
			return nil, fmt.Errorf("parse %s: %w", file, err)
		}
		templates[name] = cloned
	}

	s := &Server{mux: http.NewServeMux(), templates: templates, startedAt: time.Now()}
	s.routes()
	return s, nil
}

func (s *Server) Handler() http.Handler {
	return securityHeaders(s.mux)
}

func (s *Server) routes() {
	s.mux.HandleFunc("GET /{$}", s.home)
	s.mux.HandleFunc("GET /catalog", s.catalog)
	s.mux.HandleFunc("GET /catalog/{$}", func(w http.ResponseWriter, r *http.Request) {
		http.Redirect(w, r, "/catalog", http.StatusPermanentRedirect)
	})
	s.mux.HandleFunc("GET /catalog/products/{slug}", s.productNotFound)
	s.mux.HandleFunc("GET /catalog/{slug}", s.category)
	s.mux.HandleFunc("GET /search", s.search)
	s.mux.HandleFunc("GET /cart", s.cart)
	s.mux.HandleFunc("GET /checkout", s.checkout)
	s.mux.HandleFunc("GET /about", s.infoPage("О компании", "Здесь будет фактическая информация о Golden Greens, её задачах и текущем статусе.", "О компании", "Информация будет опубликована после подтверждения исходных данных.", nil))
	s.mux.HandleFunc("GET /contact", s.infoPage("Контакты", "Контактные данные будут опубликованы после подтверждения рабочих каналов связи.", "Связаться с Golden Greens", "Публичные адреса и формы связи пока не настроены.", nil))
	s.mux.HandleFunc("GET /delivery", s.infoPage("Доставка", "Условия доставки будут добавлены после определения логистики и ассортимента.", "Информация о доставке", "Сроки, регионы и стоимость доставки пока не заявляются.", nil))
	s.mux.HandleFunc("GET /payment", s.infoPage("Оплата", "Платёжные методы пока не подключены.", "Варианты оплаты", "Эта страница описывает будущий раздел; оплатить заказ через сайт сейчас нельзя.", nil))
	s.mux.HandleFunc("GET /guarantee", s.infoPage("Гарантия и возврат", "Условия для разных типов товаров требуют отдельной подготовки.", "Гарантия и возврат", "Правила будут опубликованы до запуска реальных продаж.", nil))
	s.mux.HandleFunc("GET /cooperation", s.infoPage("Сотрудничество", "Раздел для поставщиков и потенциальных инженерных партнёров.", "Сотрудничество", "Коммерческие предложения и партнёрские условия пока не опубликованы.", nil))
	s.mux.HandleFunc("GET /help", s.infoPage("Помощь", "Справочный раздел платформы Golden Greens.", "Центр помощи", "Материалы поддержки появятся по мере запуска функций сайта.", nil))
	s.mux.HandleFunc("GET /services", s.infoPage("Услуги и разработка", "Направление для инженерных проектов, автоматизации и CEA.", "Услуги и разработки", "Страница обозначает направление платформы, а не подтверждает доступность конкретной услуги или производственной мощности.", []InfoItem{
		{Title: "CEA и контролируемая среда", Description: "Архитектура систем выращивания, климат-контроль и взаимосвязи инженерных подсистем."},
		{Title: "Системная интеграция", Description: "Связь оборудования, сенсоров, контроллеров, edge-инфраструктуры и мониторинга."},
		{Title: "Прототипирование и R&D", Description: "Инженерные прототипы и проверяемые разработки по мере подтверждения возможностей."},
	}))
	s.mux.HandleFunc("GET /blog", s.infoPage("Блог", "Статьи и заметки о технологиях контролируемого выращивания.", "Технические заметки", "Публикации пока не добавлены. Раздел подготовлен для будущего контента.", nil))
	s.mux.HandleFunc("GET /knowledge", s.infoPage("Инженерная база знаний", "Документация, руководства, схемы и инженерные инструменты.", "Engineering Center", "Библиотека знаний находится в подготовке; здесь не показаны фиктивные статьи или инструменты.", []InfoItem{
		{Title: "Технические материалы", Description: "Структурированные документы и инструкции с указанием источников и статуса проверки."},
		{Title: "SVG и схемы", Description: "Будущая библиотека инженерных иллюстраций, схем и повторно используемых элементов."},
		{Title: "Расчётные инструменты", Description: "Калькуляторы и симуляторы будут добавляться с описанием моделей и ограничений."},
	}))
	s.mux.HandleFunc("GET /account", s.infoPage("Личный кабинет", "Профиль пользователя не активирован.", "Личный кабинет", "Регистрация, авторизация и персональные данные ещё не подключены.", nil))
	s.mux.HandleFunc("GET /favorites", s.infoPage("Избранное", "Сохранение товаров пока не подключено.", "Избранное", "После добавления каталога и устойчивого хранения состояния можно будет реализовать списки избранного.", nil))
	s.mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, _ *http.Request) {
		w.Header().Set("Content-Type", "text/plain; charset=utf-8")
		w.WriteHeader(http.StatusOK)
		_, _ = w.Write([]byte("ok\n"))
	})
	s.mux.HandleFunc("GET /readyz", func(w http.ResponseWriter, _ *http.Request) {
		w.Header().Set("Content-Type", "text/plain; charset=utf-8")
		w.WriteHeader(http.StatusOK)
		_, _ = w.Write([]byte("ready\n"))
	})
	staticFS, err := fs.Sub(assets, "static")
	if err != nil {
		panic(fmt.Errorf("sub static filesystem: %w", err))
	}
	s.mux.Handle("GET /static/", http.StripPrefix("/static/", http.FileServer(http.FS(staticFS))))
	s.mux.HandleFunc("GET /{path...}", s.notFound)
}

func (s *Server) home(w http.ResponseWriter, r *http.Request) {
	s.render(w, http.StatusOK, "home", PageData{
		Title:       "Среда для роста. Инженерия для результата.",
		Description: "Golden Greens — единая точка входа в агротехнологии, оборудование и инженерные знания для контролируемого выращивания.",
		Path:        r.URL.Path, Categories: categories,
	})
}

func (s *Server) catalog(w http.ResponseWriter, r *http.Request) {
	s.render(w, http.StatusOK, "catalog", PageData{
		Title: "Каталог", Description: "Направления каталога Golden Greens.", Path: r.URL.Path, Categories: categories,
	})
}

func (s *Server) category(w http.ResponseWriter, r *http.Request) {
	slug := r.PathValue("slug")
	for _, c := range categories {
		if c.Slug == slug {
			s.render(w, http.StatusOK, "category", PageData{
				Title: c.Name, Description: c.Description, Path: r.URL.Path,
				Categories: categories, Category: c, HasCategory: true,
			})
			return
		}
	}
	s.notFound(w, r)
}

func (s *Server) productNotFound(w http.ResponseWriter, r *http.Request) {
	// No real product data source is configured. Unknown products must never
	// appear as successful product pages with fabricated values.
	s.notFound(w, r)
}

func (s *Server) search(w http.ResponseWriter, r *http.Request) {
	q := strings.TrimSpace(r.URL.Query().Get("q"))
	if len([]rune(q)) > maxSearchLength {
		q = string([]rune(q)[:maxSearchLength])
	}
	s.render(w, http.StatusOK, "search", PageData{
		Title: "Поиск", Description: "Поиск по опубликованным товарам и материалам Golden Greens.",
		Path: r.URL.Path, Query: q, HasQuery: q != "", Categories: categories,
	})
}

func (s *Server) cart(w http.ResponseWriter, r *http.Request) {
	s.render(w, http.StatusOK, "cart", PageData{
		Title: "Корзина", Description: "Корзина Golden Greens.", Path: r.URL.Path,
	})
}

func (s *Server) checkout(w http.ResponseWriter, r *http.Request) {
	s.render(w, http.StatusOK, "checkout", PageData{
		Title: "Оформление заказа", Description: "Оформление заказов пока не активировано.", Path: r.URL.Path,
	})
}

func (s *Server) infoPage(title, description, kicker, infoText string, items []InfoItem) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		s.render(w, http.StatusOK, "info", PageData{
			Title: title, Description: description, Path: r.URL.Path,
			Kicker: kicker, Lead: description, InfoTitle: title, InfoText: infoText, InfoItems: items,
		})
	}
}

func (s *Server) notFound(w http.ResponseWriter, r *http.Request) {
	s.render(w, http.StatusNotFound, "notfound", PageData{
		Title: "Страница не найдена", Description: "Запрошенная страница не существует.", Path: r.URL.Path,
	})
}

func (s *Server) render(w http.ResponseWriter, status int, name string, data PageData) {
	if data.Title == "" {
		data.Title = "Golden Greens"
	}
	if data.Description == "" {
		data.Description = "Инженерная платформа Golden Greens."
	}
	var body bytes.Buffer
	if err := s.templates[name].ExecuteTemplate(&body, "base.html", data); err != nil {
		slog.Error("render page", "template", name, "error", err)
		http.Error(w, "internal server error", http.StatusInternalServerError)
		return
	}
	w.Header().Set("Content-Type", "text/html; charset=utf-8")
	w.Header().Set("Cache-Control", "no-store")
	w.WriteHeader(status)
	_, _ = body.WriteTo(w)
}

func securityHeaders(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("X-Content-Type-Options", "nosniff")
		w.Header().Set("X-Frame-Options", "DENY")
		w.Header().Set("Referrer-Policy", "strict-origin-when-cross-origin")
		w.Header().Set("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
		w.Header().Set("Content-Security-Policy", "default-src 'self'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; object-src 'none'; img-src 'self' data:; style-src 'self'; script-src 'self'")
		next.ServeHTTP(w, r)
	})
}
