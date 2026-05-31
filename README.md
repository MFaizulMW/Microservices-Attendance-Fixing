# Mini E-Commerce Microservices

Sistem e-commerce sederhana dengan 3 service FastAPI yang saling terhubung.

## Struktur Service

```
mini-ecommerce/
├── user_service/      # Port 8001
│   └── main.py
├── product_service/   # Port 8002
│   └── main.py
├── order_service/     # Port 8003
│   └── main.py
└── requirements.txt
```

## Kenapa Microservice, Bukan Monolith?

| Aspek | Monolith | Microservice |
|-------|----------|--------------|
| Deploy | 1 aplikasi besar | Tiap service deploy sendiri |
| Scale | Scale semua atau tidak | Scale hanya service yang butuh |
| Teknologi | Satu bahasa/framework | Tiap service bisa beda stack |
| Fault | 1 bug bisa matikan semua | Service lain tetap jalan |
| Tim | 1 tim besar | Tim kecil per service |

Pada proyek ini, **User**, **Product**, dan **Order** berjalan di proses dan port berbeda.
Order Service memanggil User & Product Service lewat HTTP — bukan function call langsung — sehingga
masing-masing bisa di-deploy, di-scale, dan dikembangkan secara independen.





