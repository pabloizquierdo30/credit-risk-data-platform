"""Generate a small synthetic dataset with the exact Freddie Mac file layout.

Why: the real data needs a registered account and cannot be redistributed, so
CI (GitHub Actions) and anyone cloning the repo need something to run the dbt
pipeline end to end. The numbers are invented but behave plausibly:

* lower credit scores and higher LTV/DTI -> higher monthly roll to delinquency;
* delinquent loans can cure, keep rolling, or end in a short sale / REO with a loss;
* performing loans amortise and prepay at a constant monthly rate.

The output must never be presented as real Freddie Mac data.
"""

from __future__ import annotations

import math
import random
from datetime import date
from pathlib import Path

from .schema import MONTHLY_PERFORMANCE_COLUMNS, ORIGINATION_COLUMNS

STATES = ["CA", "TX", "FL", "NY", "IL", "PA", "OH", "GA", "NC", "MI", "WA", "AZ"]
SELLERS = ["Bank A", "Bank B", "Mortgage Co C", "Other sellers"]
BASE_RATE = {2018: 4.6, 2019: 4.0, 2020: 3.1, 2021: 3.0, 2022: 5.2, 2023: 6.8}

MONTHLY_PREPAY = 0.008  # ~9% CPR
SEVERITY = 0.30  # loss given default on the remaining balance


def _add_months(d: date, n: int) -> date:
    y, m = divmod(d.month - 1 + n, 12)
    return date(d.year + y, m + 1, 1)


def _yyyymm(d: date) -> str:
    return f"{d.year}{d.month:02d}"


def _annuity_balance(upb: float, annual_rate: float, term: int, payments_made: int) -> float:
    r = annual_rate / 100 / 12
    if payments_made >= term:
        return 0.0
    factor = (1 + r) ** term
    return upb * (factor - (1 + r) ** payments_made) / (factor - 1)


def _blank_row(columns: list[str]) -> dict[str, str]:
    return {c: "" for c in columns}


def _make_loan(rng: random.Random, vintage: int, seq: int) -> dict[str, str]:
    row = _blank_row(ORIGINATION_COLUMNS)
    first_payment = date(vintage, rng.randint(1, 12), 1)
    term = rng.choice([360] * 9 + [180])
    score = int(min(830, max(580, rng.gauss(745, 45))))
    ltv = int(min(97, max(30, rng.gauss(75, 14))))
    dti = int(min(50, max(10, rng.gauss(35, 9))))
    upb = round(rng.uniform(80_000, 650_000), -3)
    rate = round(BASE_RATE[vintage] + rng.gauss(0, 0.35) + (760 - score) / 400, 3)

    row.update(
        credit_score=str(score) if rng.random() > 0.005 else "9999",  # 9999 = not available
        first_payment_date=_yyyymm(first_payment),
        first_time_homebuyer_flag=rng.choice(["Y", "N", "N", "N"]),
        maturity_date=_yyyymm(_add_months(first_payment, term - 1)),
        mortgage_insurance_pct="0" if ltv <= 80 else str(rng.choice([12, 25, 30])),
        number_of_units="1",
        occupancy_status=rng.choice(["P"] * 8 + ["I", "S"]),
        original_cltv=str(ltv),
        original_dti=str(dti),
        original_upb=str(int(upb)),
        original_ltv=str(ltv),
        original_interest_rate=f"{rate:.3f}",
        channel=rng.choice(["R", "R", "C", "B"]),
        prepayment_penalty_flag="N",
        amortization_type="FRM",
        property_state=rng.choice(STATES),
        property_type=rng.choice(["SF"] * 7 + ["PU", "CO"]),
        postal_code=f"{rng.randint(100, 999)}00",
        loan_sequence_number=f"F{str(vintage)[2:]}Q{(first_payment.month - 1) // 3 + 1}{seq:07d}",
        loan_purpose=rng.choice(["P", "P", "C", "N"]),
        original_loan_term=str(term),
        number_of_borrowers=rng.choice(["1", "2"]),
        seller_name=rng.choice(SELLERS),
        servicer_name=rng.choice(SELLERS),
        special_eligibility_program="9",
        relief_refinance_indicator="N",
        property_valuation_method=rng.choice(["2", "3"]),
        interest_only_indicator="N",
        mi_cancellation_indicator="7" if ltv <= 80 else "N",
    )
    return row


def _roll_probability(loan: dict[str, str]) -> float:
    """Monthly probability that a current loan misses a payment."""
    score = int(loan["credit_score"]) if loan["credit_score"] != "9999" else 700
    logit = -6.2 - 0.018 * (score - 740) + 0.03 * (int(loan["original_ltv"]) - 75)
    logit += 0.025 * (int(loan["original_dti"]) - 35)
    return 1 / (1 + math.exp(-logit))


def _simulate(rng: random.Random, loan: dict[str, str], end: date) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    first = date(int(loan["first_payment_date"][:4]), int(loan["first_payment_date"][4:]), 1)
    term = int(loan["original_loan_term"])
    rate = float(loan["original_interest_rate"])
    upb = float(loan["original_upb"])
    p_roll = _roll_probability(loan)

    dlq = 0  # months delinquent
    paid = 0  # installments paid
    period = first
    age = 0
    while period <= end:
        row = _blank_row(MONTHLY_PERFORMANCE_COLUMNS)
        u = rng.random()
        zero_balance_code = ""

        if dlq == 0:
            if u < MONTHLY_PREPAY:
                zero_balance_code = "01"  # prepaid or matured
            elif u < MONTHLY_PREPAY + p_roll:
                dlq = 1
            else:
                paid += 1
        else:
            cure = 0.35 if dlq <= 2 else 0.12
            liquidate = 0.0 if dlq < 6 else 0.15
            if u < cure:
                paid += dlq + 1
                dlq = 0
            elif u < cure + liquidate:
                zero_balance_code = rng.choice(["03", "09", "09"])  # short sale / REO
            else:
                dlq += 1

        balance = _annuity_balance(upb, rate, term, paid)
        if paid >= term:
            zero_balance_code = "01"

        row.update(
            loan_sequence_number=loan["loan_sequence_number"],
            monthly_reporting_period=_yyyymm(period),
            current_actual_upb=f"{0 if zero_balance_code else balance:.2f}",
            current_loan_delinquency_status=str(dlq),
            loan_age=str(age),
            remaining_months_to_legal_maturity=str(term - age - 1),
            modification_flag="",
            current_interest_rate=f"{rate:.3f}",
            current_non_interest_bearing_upb="0.00",
            due_date_of_last_paid_installment=_yyyymm(_add_months(first, max(paid - 1, 0))),
            delinquency_due_to_disaster="",
            borrower_assistance_status_code="",
            interest_bearing_upb=f"{0 if zero_balance_code else balance:.2f}",
        )

        if zero_balance_code:
            row.update(
                zero_balance_code=zero_balance_code,
                zero_balance_effective_date=_yyyymm(period),
                zero_balance_removal_upb=f"{balance:.2f}",
            )
            if zero_balance_code in ("03", "09"):
                loss = balance * SEVERITY * rng.uniform(0.6, 1.4)
                expenses = balance * 0.05
                row.update(
                    net_sale_proceeds=f"{balance - loss:.2f}",
                    total_expenses=f"{-expenses:.2f}",
                    actual_loss_calculation=f"{-(loss + expenses):.2f}",
                )
            rows.append(row)
            break

        rows.append(row)
        period = _add_months(period, 1)
        age += 1

    return rows


def generate(
    landing_dir: Path,
    vintages: range = range(2018, 2023),
    loans_per_vintage: int = 400,
    end: date = date(2023, 12, 1),
    seed: int = 42,
) -> list[Path]:
    """Write sample_orig_YYYY.txt / sample_svcg_YYYY.txt files into `landing_dir`."""
    rng = random.Random(seed)
    landing_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    for vintage in vintages:
        loans = [_make_loan(rng, vintage, i) for i in range(loans_per_vintage)]
        perf = [r for loan in loans for r in _simulate(rng, loan, end)]

        for name, columns, rows in (
            (f"sample_orig_{vintage}.txt", ORIGINATION_COLUMNS, loans),
            (f"sample_svcg_{vintage}.txt", MONTHLY_PERFORMANCE_COLUMNS, perf),
        ):
            path = landing_dir / name
            with path.open("w", encoding="utf-8", newline="\n") as f:
                for r in rows:
                    f.write("|".join(r[c] for c in columns) + "\n")
            written.append(path)

    return written
