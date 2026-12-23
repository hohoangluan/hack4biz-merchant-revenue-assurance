"""Đối chiếu độc lập từ đầu vào. """
from pathlib import Path
from math import isfinite
from zipfile import ZipFile
from xml.etree.ElementTree import fromstring
import pytest
from openpyxl import load_workbook

MODEL = Path(__file__).resolve().parents[3] / 'docs/submission/financial-model.xlsx'


@pytest.fixture(scope="module")
def data():
    return load_workbook(MODEL, data_only=True)


def eq(actual, expected):
    assert actual == pytest.approx(expected, abs=0.005, rel=1e-12)


def test_structure_and_live_cells(data):
    formulas = load_workbook(MODEL)
    assert set(formulas.sheetnames) == {"Inputs", "Scenarios", "Cash flows", "Unit economics",
                                      "Comparison", "Sensitivity", "Sources"}
    for sheet in formulas:
        for row in sheet:
            for cell in row:
                result = data[sheet.title][cell.coordinate]
                assert result.data_type != "e", (sheet.title, cell.coordinate)
                if cell.data_type == "f":
                    assert result.value is not None, (sheet.title, cell.coordinate)
                    assert "#REF!" not in cell.value
                    if isinstance(result.value, float):
                        assert isfinite(result.value)
    for sheet, addresses in {"Scenarios": ["16", "17", "18", "21", "25"],
                             "Unit economics": ["7", "16", "22", "27", "39"]}.items():
        for c in "CDE":
            for r in addresses:
                assert formulas[sheet][c+r].data_type == "f"
    for r in range(4, 70):
        assert data["Inputs"][f"F{r}"].value in ("[Case]", "[Source]", "[Assumption]")
        assert data["Inputs"][f"G{r}"].value
        assert set(data["Inputs"][f"H{r}"].value.split(", ")) <= {c.value for c in data["Sources"]["A"]}
    for r in range(5, 14):
        link = formulas["Sources"][f"E{r}"]
        assert link.hyperlink.target == link.value and link.value.startswith("https://")
    with ZipFile(MODEL) as archive:
        assert archive.testzip() is None
        for path in archive.namelist():
            if path.startswith("xl/worksheets/sheet") and path.endswith(".xml"):
                root = fromstring(archive.read(path))
                tags = [e.tag.split("}")[-1] for e in root]
                for t in ("hyperlinks", "pageMargins", "printOptions", "pageSetup"):
                    assert tags.count(t) <= 1
                if "hyperlinks" in tags:
                    assert tags.index("hyperlinks") < tags.index("pageMargins")


def drivers(data, col="D"):
    return {r: data["Inputs"][f"{col}{r}"].value for r in range(4, 70)}


def simulate(a, option="D", size=1, margin=1, cost=1):
    # Rebuild from buyer cohorts, without using intermediate worksheet totals.
    internal = a[10]*a[11]*a[12]*a[13]*size
    partner = a[14]*a[15]*size
    n = internal + partner
    fraction = min(1, a[24]*(a[23]/a[22])**a[25])
    retained = 1
    fee = a[22]*fraction*12
    agent = a[36]*fraction*12
    if option == "A":
        retained = min(1, a[51]*(a[23]/a[22])**a[25])
        fee, agent = 12*retained*a[22], 12*retained*a[36]
    elif option == "B":
        fee, agent = 12*a[52]*a[54], 12*a[36]*a[53]/a[50]*a[54]
    elif option == "C":
        fee, agent = a[55]*a[56]*a[57], 12*a[56]*a[36]
    cash = [-cost*((a[38]+a[39]+a[40])*a[43]+a[41]*a[44]+a[42]*a[45])]
    fixed = 12*(a[43]*a[46] + sum(a[k] for k in (47,48,49)))
    expense = -cash[0]
    gains = prev = 0
    annual = []
    for rate in (a[5], a[6], a[7]):
        active = n*rate
        new = max(0, rate-prev*a[32])
        onboarding = new*(internal*a[33]+partner*(a[33]+a[34]))
        banking = margin*active*retained*(a[26]*a[27]*a[28]+a[29]*a[30]*a[31])
        income = banking+active*fee
        out = cost*(fixed+onboarding+active*(agent+12*a[35]*retained+fee*a[37]))
        annual.append((active,active*fraction,n*new,partner*new,income,out))
        expense += out
        gains += income
        cash.append(income-out)
        prev = rate
    npv = sum(x/(1+a[4])**j for j,x in enumerate(cash))
    payback = "Not within 36 months"
    for j in range(1,4):
        if sum(cash[:j+1]) >= 0:
            payback = 12*(j-1+abs(sum(cash[:j]))/cash[j])
            break
    return npv, gains/expense-1, payback, cash, annual, expense, gains


@pytest.mark.parametrize("c,start,npv0,roi0", [
    ("C",3,-1918024606,-92.32), ("D",7,189545700,17.14), ("E",11,14261159120,381.33)])
def test_cash_and_merchant(data,c,start,npv0,roi0):
    a = drivers(data,c)
    assert [a[i] for i in range(4,10)] == [.12,.2,.5,.8,1760,6]
    npv,roi,pay,cash,annual,cost,gains = simulate(a)
    s = lambda r: data["Scenarios"][f"{c}{r}"].value
    assert round(npv)==npv0 and round(roi*100,2)==roi0
    for r,x in [(14,gains),(15,cost),(16,npv),(17,roi),(19,0)]:
        eq(s(r),x)
    if isinstance(pay,str):
        assert s(18)==pay
    else:
        eq(s(18),pay)
    gross = a[9]*a[17]*a[18]*a[19]/a[8]
    free,paid = gross*a[20],gross*a[21]-12*a[22]
    eq(s(6),free)
    eq(s(7),paid)
    eq(s(8),paid-free)
    if c=="D":
        assert paid>free>0
    net = 0
    for j,x in enumerate(cash):
        cf = lambda r: data["Cash flows"].cell(r,start+j).value
        eq(cf(24),x)
        eq(cf(25),sum(cash[:j+1]))
        eq(cf(26),x/1.12**j)
        eq(cf(9),cf(11))
        eq(cf(27),0)
        if j:
            for r,xx in zip((4,5,6,7,14,21),annual[j-1]):
                eq(cf(r),xx)
            expected = cf(5)*paid+(cf(4)-cf(5))*free
            eq(cf(10),expected)
            net += expected
    eq(s(20),net)
    eq(s(24),simulate(a|{14:0})[0])
    if isinstance(s(25),int) and s(25)>0:
        assert simulate(a|{14:1,15:s(25)})[0]>=0>simulate(a|{14:1,15:s(25)-1})[0]
    if isinstance(s(21),int):
        n = a[10]*a[11]*a[12]*a[13]+a[14]*a[15]
        assert simulate(a,size=s(21)/n)[0]>=0>simulate(a,size=(s(21)-1)/n)[0]
    if 0<s(22)<1:
        eq(simulate(a|{24:s(22)})[0],0)
    if s(23)>0:
        eq(simulate(a|{27:s(23)})[0],0)


def test_alternatives_and_stress(data):
    a=drivers(data)
    for row,kind in enumerate("ABCD",4):
        eq(data["Comparison"][f"H{row}"].value,simulate(a,kind)[0])
    table=data["Sensitivity"]
    for r in range(4,11):
        p,e=table[f"B{r}"].value,table[f"C{r}"].value
        eq(table[f"F{r}"].value,simulate(a|{22:p,25:e})[0])
    assert table["D4"].value>table["D5"].value>table["D6"].value
    for r,key in enumerate((24,26,27,28,31,14,32),14):
        for c,d in zip("BCD","EFG"):
            eq(table[f"{d}{r}"].value,simulate(a|{key:table[f"{c}{r}"].value})[0])
    for r,key in enumerate((26,29,24),23):
        eq(table[f"F{r}"].value,simulate(a|{key:0})[0])
    eq(table["F26"].value,simulate(a,cost=1+a[60])[0])
    eq(table["F27"].value,simulate(a|{24:drivers(data,"C")[24]},size=1-a[61],
                                  margin=1-a[61],cost=1+a[60])[0])
    assert table["F27"].value<0
    for row,refs in enumerate(((7,4,9),(5,5,5),(8,6,10)),32):
        eq(table[f"F{row}"].value,min(table[f"F{r}"].value for r in refs))

    full = simulate(a)[0]
    only_internal = simulate(a|{14: 0})[0]
    external_at_risk = full-only_internal-(simulate(a,margin=0)[0]-simulate(a|{14: 0},margin=0)[0])
    eq(table["E39"].value, full-a[64]*external_at_risk)
    eq(table["F39"].value, full/external_at_risk)

    rate = table["C43"].value
    eq(simulate(a|{22:a[58], 23:a[58], 24:rate})[0], full)
