"""Собирает feed/avito.xml для автозагрузки Авито (Юрист Кредит)."""
from xml.sax.saxutils import escape
RAW = "https://raw.githubusercontent.com/mrpakleonid-hue/avito-mcp/main/feed/img/"

DESC_A = """<p><strong>Сколько вы платите всем банкам и МФО каждый месяц — и уже не справляетесь?</strong> Напишите нам эту сумму. Уменьшим ваш платёж в 5 раз, а долги спишем через банкротство. Через год вы будете жить без долгов.</p>
<p>Было 25 000 ₽ в месяц банкам → стало 5 000 ₽ нам.<br>Было 50 000 ₽ → стало 10 000 ₽.</p>
<p>👉 Напишите в чат сумму ваших платежей — посчитаем ваш новый платёж за 5 минут.</p>
"""
DESC_B = """<p><strong>Долги душат, звонят коллекторы, арестовали карту?</strong> Позвоните — за 10 минут скажем, можно ли списать именно ваши долги.</p>
"""
COMMON = """<ul>
<li>Спишем кредиты, микрозаймы, кредитные карты, налоги и долги ЖКХ — по закону, через суд</li>
<li>Остановим звонки коллекторов, аресты и удержания с зарплаты</li>
<li>Сохраним единственное жильё</li>
<li>Оплата частями от 4 000 ₽ в месяц — без процентов и банков</li>
<li>Работаем с 2014 года</li>
<li>Официальный договор, личный юрист, полная конфиденциальность</li>
</ul>
<p>Консультация бесплатно — по телефону, в офисе или онлайн.<br>📞 Звоните или напишите в чат «ДОЛГ» — ответим за 5 минут.</p>
<p><em>Абонентское обслуживание: 4 000 ₽/мес до 36 мес. или 10 000 ₽/мес до 12 мес. Обязательные расходы процедуры оплачиваются отдельно.</em></p>"""

TITLE_A = "Уменьшим платежи по долгам в 5 раз"
TITLE_B = "Банкротство физлиц. Остановим коллекторов"

# (Id, AvitoId старого объявления, адрес, вариант)
ADS = [
    ("UK-ESS-1", 3574620156, "Ставропольский край, Ессентуки, Пятигорская ул., 139", "A"),
    ("UK-KIS-1", 3958342704, "Ставропольский край, Кисловодск, пр-т Победы, 94", "A"),
    ("UK-ZHV-1", 3957662576, "Ставропольский край, Железноводск, ул. Ленина", "A"),
    ("UK-SPB-1", 7285682162, "Санкт-Петербург, Невский пр-т", "A"),
    ("UK-PYA-1", 3958262403, "Ставропольский край, Пятигорск, пр-т 40 лет Октября, 51А", "B"),
    ("UK-MV-1", 3958339389, "Ставропольский край, Минераловодский муниципальный округ, Минеральные Воды, пр-т 22-го Партсъезда", "B"),
    ("UK-GEO-1", 3957773718, "Ставропольский край, Георгиевский муниципальный округ, Георгиевск, ул. Калинина, 95", "B"),
    ("UK-ROS-1", 7285902094, "Ростовская обл., Ростов-на-Дону, Ворошиловский пр-т", "B"),
]

def multi(tag, vals):
    return f"<{tag}>" + "".join(f"<Option>{escape(v)}</Option>" for v in vals) + f"</{tag}>"

def ad(id_, avito_id, address, v):
    title = TITLE_A if v == "A" else TITLE_B
    desc = (DESC_A if v == "A" else DESC_B) + COMMON
    img = "avito-hook.png" if v == "A" else "avito-collectors.png"
    return f"""  <Ad>
    <Id>{id_}</Id>
    <AvitoId>{avito_id}</AvitoId>
    <ListingFee>Package</ListingFee>
    <AdStatus>Free</AdStatus>
    <ContactMethod>По телефону и в сообщениях</ContactMethod>
    <Category>Предложение услуг</Category>
    <ServiceType>Деловые услуги</ServiceType>
    <ServiceSubtype>Юридические услуги</ServiceSubtype>
    <ServiceSubspecies>Финансовые обязательства</ServiceSubspecies>
    {multi("FinanceSpecialization", ["Банкротство, списание задолженности", "Защита по кредитным спорам", "Реструктуризация долгов"])}
    <LegalStatus>Юридическая компания</LegalStatus>
    <WorkExperience>10 лет и больше</WorkExperience>
    {multi("FormatWork", ["Сопровождение до результата", "Долгосрочное сотрудничество или абонентское сопровождение"])}
    {multi("TypesOfCourts", ["Суды общей юрисдикции", "Арбитражные суды"])}
    {multi("WorkWith", ["Физические лица", "Самозанятые"])}
    {multi("MethodOfBankruptcy", ["Судебное", "Внесудебное"])}
    {multi("HelpIsProvided", ["Заёмщик"])}
    {multi("TypesOfLoans", ["Потребительский кредит", "Кредитная карта", "Микрозайм", "Ипотека", "Автокредит"])}
    {multi("TypesOfDebt", ["Кредит", "Кредитная карта", "Микрозайм", "Ипотека", "Задолженность по налогам", "Задолженность по распискам", "Задолженность по штрафам", "Задолженность по договорам", "Задолженность по ЖКХ"])}
    {multi("DifficultSituations", ["Долг передан коллекторам", "Много кредиторов", "Есть судебное решение", "Идёт исполнительное производство, есть аресты", "Есть поручитель или созаёмщик"])}
    <TakeUrgentOrders>Да</TakeUrgentOrders>
    {multi("Place", ["Удалённо", "У себя"])}
    <Prepayment>Нет</Prepayment>
    <Consultations>Есть</Consultations>
    <WorkWithContract>Да</WorkWithContract>
    <Price>4000</Price>
    <Title>{escape(title)}</Title>
    <Description><![CDATA[{desc}]]></Description>
    <Address>{escape(address)}</Address>
    <Images><Image url="{RAW}{img}"/></Images>
  </Ad>
"""

if __name__ == "__main__":
    import sys
    only = sys.argv[1:]  # пусто = все
    body = "".join(ad(*a) for a in ADS if not only or a[0] in only)
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<Ads formatVersion="3" target="Avito.ru">\n' + body + "</Ads>\n"
    open("feed/avito_ready.xml", "w").write(xml)
    print(len(xml), "bytes,", body.count("<Ad>"), "ads")
