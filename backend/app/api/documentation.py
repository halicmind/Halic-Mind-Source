"""Presentation metadata only. Keep the generated schemas and validation intact."""
from fastapi import FastAPI

DESCRIPTION = """
Haliç Mind, öğrencilerin dönemlerini, derslerini, ödevlerini ve çalışma sürelerini
takip ettiği bağımsız bir akademik planlama uygulamasıdır. FastAPI istekleri
Pydantic ile doğrular. SQLAlchemy üzerinden PostgreSQL verilerine erişir.

### İlk istek
**GET /health** ile bağlantıyı kontrol edin. Ardından **GET /api/v1/catalog/courses**
için **Try it out** seçip `program_id=22` ve `limit=2` girin. `limit=0` doğrulama hatası (422) verir.

### Öğrenci oturumu
**Authorize** penceresinde username alanına doğrulanmış okul e-postanızı yazın.
Parolanızı girin ve client alanlarını boş bırakın. Swagger erişim belirtecini
Bearer JWT olarak gönderir. **GET /api/v1/assignments** ile kendi ödevlerinizi listeleyin.
Tarayıcıda açık bir öğrenci oturumu varsa çerezle de giriş yapılabilir.
Canlı ortamda yazma işlemleri kayıtları değiştirir. Parola ve belirteçleri paylaşmayın.

[ReDoc](/redoc) · [OpenAPI şeması](/openapi.json)
"""

TAGS = [{'name': name, 'description': description} for name, description in {
    'system': 'Servisin ve PostgreSQL kataloğunun erişilebilirliği.',
    'catalog': 'Oturum açmadan fakülte, bölüm, müfredat ve ders arama.',
    'auth': 'Öğrenci kaydı, e-posta doğrulama, oturum açma ve parola sıfırlama.',
    'users': 'Oturum sahibi ve kişisel veri dışa aktarımı.',
    'academic profile': 'Öğrencinin bölüm, müfredat ve sınıf bilgileri.',
    'academic terms': 'Akademik dönemler ve döneme uygun ders önerileri.',
    'personal courses': 'Kişisel ders kayıtları ve sonuçları. Resmî kayıt oluşturmaz.',
    'assignments': 'Ödevlerin teslim tarihleri ve durumları. Tamamlama okula teslim yapmaz.',
    'exams': 'Genel takvim aralıkları, doğrulanmış sınav saatleri ve şube seçimleri.',
    'integrations': 'Google Classroom bağlantısı, önizleme ve onaylı aktarım.',
    'halicx': 'HaliçX uzantısı ile eşleştirme ve seçilen içeriklerin aktarımı.',
    'study': 'Elle girilen çalışma süreleri ve arşiv işlemleri.',
    'analytics': 'Çalışma günlüğünden hesaplanan süreler.',
}.items()]

PARAMETERS = {
    'academic_unit_id': 'Fakülte veya akademik birim kimliği.',
    'program_id': 'Bölüm kimliği. Ders kataloğunda örneğin 22.',
    'curriculum_id': 'Ders planının kimliği.',
    'limit': 'Bir sayfada döndürülecek en fazla kayıt sayısı.',
    'offset': 'Sonuçların başından atlanacak kayıt sayısı.',
    'q': 'Arama metni.', 'term_id': 'Akademik dönem kimliği.',
    'enrollment_id': 'Öğrencinin kişisel ders kaydının kimliği.',
    'assignment_id': 'Kişisel ödev kaydının kimliği.',
    'include_archived': 'Arşivlenen kayıtları da getirir.',
    'view': 'Ödevleri durumuna veya teslim zamanına göre süzer.',
    'sort': 'Teslim tarihi, öncelik veya eklenme zamanına göre sıralar.',
}

SUMMARIES = {
    'GET /catalog/courses': 'Program veya ders adına göre dersleri listele',
    'GET /catalog/programs': 'Akademik birime göre bölümleri listele',
    'GET /catalog/academic-units': 'Akademik birimleri listele',
    'GET /catalog/curricula': 'Ders planlarını listele',
    'POST /auth/login': 'Doğrulanmış öğrenci hesabıyla giriş yap',
    'GET /users/me': 'Oturum sahibinin bilgilerini getir',
    'GET /assignments': 'Ödevleri filtrele ve listele',
    'POST /assignments': 'Kişisel ders kaydına ödev ekle',
    'GET /exams/calendar': 'Dönem takvimini ve ders sınavlarını getir',
}


def describe_operations(app: FastAPI):
    generate = app.openapi

    def documented_schema():
        if app.openapi_schema is not None:
            return app.openapi_schema
        schema = generate()
        for path, operations in schema['paths'].items():
            for method, op in operations.items():
                key = f"{method.upper()} {path.removeprefix('/api/v1')}"
                if key in SUMMARIES:
                    op['summary'] = SUMMARIES[key]
                for param in op.get('parameters', []):
                    if param['name'] in PARAMETERS:
                        param.setdefault('description', PARAMETERS[param['name']])
                responses = op['responses']
                if op.get('security'):
                    responses.setdefault('401', {'description': 'Geçerli ve doğrulanmış öğrenci oturumu gerekli.'})
                if '422' in responses:
                    responses['422']['description'] = 'Parametre veya istek gövdesi doğrulanamadı. detail içindeki loc alanını inceleyin.'
                if key == 'GET /catalog/courses':
                    responses['200']['description'] = 'Filtrelere uyan dersler. Eşleşme yoksa boş liste döner.'
                if key == 'POST /assignments':
                    responses['201']['description'] = 'Ödev oluşturuldu. Yanıtta kayıt kimliği ve teslim zamanı yer alır.'
        return schema

    app.openapi = documented_schema
