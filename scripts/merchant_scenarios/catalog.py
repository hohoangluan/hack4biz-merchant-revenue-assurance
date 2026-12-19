"""Synthetic facts authored independently of competition orders and Finora outputs."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Order:
    amount: int
    day: str
    rail: str = "VIETQR"
    # Amount, payment rail. One independent provider transaction per entry.
    parts: tuple[tuple[int, str], ...] = ()
    cancelled: bool = False
    # Each refund is for the last successful capture, amounts in whole VND.
    refunds: tuple[tuple[int, str], ...] = ()
    retry: bool = False
    replay: bool = False
    replay_refund: bool = False
    hour: int = 10
    shipping: int = 0
    extra_fee: int = 0
    missing_ship: bool = False
    missing_commission: bool = False
    penalty: int = 0
    subsidy: int = 0
    missing_subsidy: bool = False


@dataclass(frozen=True)
class Batch:
    code: str
    merchant: int
    orders: tuple[Order, ...]
    # Optional date override. None means unsettled at the review cut.
    paid: str | None = "scheduled"
    bank_delta: int = 0
    header_delta: int = 0
    installments: tuple[int, ...] = ()
    adjustment: int = 0
    drawer_delta: int = 0
    stale_variance: bool = False
    ticket: str = ""


def one(code, shop, order, **kw):
    return Batch(code, shop, (order,), **kw)


def duplicate(day, *refunds, replay_refund=False):
    return Order(931_000, day, "VNPAY", ((931_000, "VNPAY"),) * 2, refunds=refunds, replay_refund=replay_refund)


def cancel(day, *refunds):
    return Order(923_000, day, cancelled=True, refunds=refunds)


def scenarios():
    return [
        one("P01", 901, Order(600_000, "09-07", parts=((240_000, "VIETQR"), (360_000, "VIETQR")))),
        one("P02", 901, Order(900_000, "09-08", parts=((300_000, "VIETQR"), (600_000, "CARD_DOM")))),
        one("P03", 901, Order(750_000, "09-09", parts=((250_000, "VIETQR"),) * 3)),
        one("P04", 901, Order(530_000, "09-10", retry=True)),
        one("P05", 901, Order(480_000, "09-11", replay=True)),
        one("P06", 901, Order(800_000, "09-14", parts=((300_000, "VIETQR"), (500_000, "VIETQR"),
                                                      (500_000, "VIETQR")))),
        one("R01", 901, duplicate("09-15")),
        one("R02", 901, duplicate("09-16", (300_000, "completed"))),
        one("R03", 901, duplicate("09-17", (931_000, "completed"))),
        one("R04", 901, duplicate("09-18", (250_000, "completed"), (681_000, "completed"))),
        one("R05", 901, duplicate("11-30", (931_000, "pending"))),
        one("R06", 901, duplicate("09-22", (931_000, "failed"))),
        one("R07", 901, duplicate("09-23", (310_000, "completed"), replay_refund=True)),
        one("R08", 901, cancel("09-24", (300_000, "completed"))),
        one("R09", 901, cancel("09-25", (400_000, "completed"), (200_000, "completed"))),
        one("R10", 901, cancel("12-01", (923_000, "pending"))),
        one("R11", 901, cancel("09-29", (200_000, "failed"), (200_000, "completed"))),
        one("R12", 901, cancel("09-30", (923_000, "completed"))),
        one("B01", 901, Order(364_470, "10-01"), bank_delta=-1_000),
        one("B02", 901, Order(438_000, "10-02"), bank_delta=12_000),
        one("B03", 901, Order(566_000, "10-05"), header_delta=-6_000),
        one("B04", 901, Order(780_000, "10-06"), installments=(300_000, 480_000)),
        one("B05", 901, Order(780_000, "10-07"), installments=(300_000, 450_000)),
        Batch("B06", 901, (Order(420_000, "10-08"), Order(180_000, "10-08")), bank_delta=-27_000),
        Batch("B07", 901, (Order(390_000, "10-09"), Order(210_000, "10-09")), adjustment=-18_000),
        one("B08", 901, Order(640_000, "10-12"), installments=(640_000, -640_000)),
        one("B09", 901, Order(640_000, "10-13"), installments=(640_000, -640_000, 640_000)),
        one("B10", 901, Order(490_000, "10-14"), header_delta=-10_000, bank_delta=10_000),
        one("B11", 901, Order(515_000, "10-15"), paid=None),
        one("C01", 902, Order(500_000, "10-12", "GHN"), paid="11-02"),
        one("C02", 902, Order(510_000, "10-13", "GHN"), paid="11-04"),
        one("C03", 902, Order(520_000, "10-14", "GHN"), paid="11-05", ticket="closed"),
        one("C04", 902, Order(530_000, "10-15", "GHN"), paid=None, ticket="closed"),
        one("C05", 902, Order(540_000, "10-16", "GHN"), paid=None, ticket="open"),
        one("C06", 902, Order(550_000, "11-11", "GHN"), paid=None),
        one("C07", 902, Order(560_000, "11-20", "GHN"), paid=None),
        one("C08", 902, Order(570_000, "11-19", "GHN"), paid=None),
        one("C09", 902, Order(600_000, "11-05", "GHN"), bank_delta=-100_000),
        Batch("C10", 902, (Order(400_000, "11-09", "GHN"), Order(300_000, "11-09", "GHN")),
              adjustment=-24_000),
        one("F01", 903, Order(500_000, "10-14", "MOMO", hour=17)),
        one("F02", 903, Order(500_000, "10-15", "MOMO")),
        one("F03", 903, Order(500_000, "10-15", "MOMO", extra_fee=2_000, shipping=20_000, missing_ship=True)),
        one("F04", 903, Order(330_000, "11-02", "CASH"), drawer_delta=20_000),
        one("F05", 903, Order(290_000, "11-03", "CASH"), drawer_delta=-15_000, stale_variance=True),
        Batch("F06", 903, (Order(270_000, "11-04", "CASH"), Order(270_000, "11-04", "CASH")),
              drawer_delta=-40_000),
        one("F07", 903, Order(280_000, "11-05", "CASH")),
        one("M01", 904, Order(480_000, "11-03", "SHOPEE", missing_commission=True, penalty=15_000)),
        one("M02", 904, Order(480_000, "11-04", "SHOPEE", extra_fee=4_000, penalty=15_000)),
        one("M03", 904, Order(450_000, "11-05", "SHOPEE", subsidy=50_000, missing_subsidy=True)),
        one("M04", 904, Order(450_000, "11-06", "SHOPEE", subsidy=50_000)),
        one("A01", 901, Order(1_000_000, "11-02"), paid=None),
        one("A02", 901, Order(1_000_001, "11-03"), paid=None),
    ]
