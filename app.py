"""House price estimator for Haute-Saintonge. Run: streamlit run app.py"""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent / "src"))
from predict import CONDITIONS, drivers, estimate, load_bundle, make_house, price_range

st.set_page_config(page_title="House price estimator - Haute-Saintonge", page_icon="🏡")


@st.cache_resource
def get_bundle() -> dict:
    return load_bundle()


def euros(value: float) -> str:
    return f"{round(value, -3):,.0f} €".replace(",", " ")


bundle = get_bundle()
communes = bundle["communes"]
typical = bundle["typical_house"]

st.title("🏡 House price estimator")
st.caption(
    "Haute-Saintonge (Charente-Maritime, France). Trained on "
    f"{int(communes['sales'].sum()):,} house sales from public DVF data, up to {bundle['trained_until'][:4]}."
)

with st.form("house"):
    code_commune = st.selectbox(
        "Commune",
        communes.index,
        index=list(communes["nom_commune"]).index("Jonzac"),
        format_func=lambda code: communes.loc[code, "nom_commune"],
    )
    left, right = st.columns(2)
    living_area = left.number_input("Living area (m²)", 20, 400, int(typical["living_area"]), step=5)
    rooms = right.number_input("Main rooms", 1, 15, int(typical["rooms"]))
    garden_m2 = left.number_input("Garden and yard (m²)", 0, 20_000, int(typical["garden_m2"]), step=100)
    agricultural_m2 = right.number_input(
        "Other land: meadow, field, woods (m²)", 0, 20_000, 0, step=500,
        help="Land sold with the house that is not garden. Above 2 ha, the model does not apply.",
    )
    outbuildings = left.number_input("Outbuildings (garage, barn...)", 0, 5, 0)
    condition = right.radio(
        "Condition", ["Unknown", *CONDITIONS], horizontal=True,
        help="Not used by the model (unknown in the data): it positions the estimate within the range.",
    )
    submitted = st.form_submit_button("Estimate", type="primary")

if submitted:
    house = make_house(bundle, code_commune, living_area, rooms, garden_m2, agricultural_m2, outbuildings)
    price = estimate(bundle, house)
    low, likely, high = price_range(bundle, price, None if condition == "Unknown" else condition)

    st.metric("Likely price", euros(likely))
    if condition == "Unknown":
        st.write(f"**Range: {euros(low)} to {euros(high)}**, which contains the real price for 8 houses out of 10.")
    else:
        st.write(
            f"**Range for a house '{condition.lower()}': {euros(low)} to {euros(high)}.** "
            "Assumption: the condition explains part of the gap between similar houses. "
            "The model itself does not know the condition."
        )

    st.subheader("What drives this estimate")
    st.caption(
        f"Change in the estimate compared with a typical house ({int(typical['living_area'])} m², "
        f"{int(typical['rooms'])} rooms, {int(typical['garden_m2'])} m² of garden, no other land, no outbuilding)."
    )
    effects = drivers(bundle, house)
    st.dataframe(
        pd.DataFrame({"Effect on the estimate": effects.map(lambda v: ("+" if v >= 0 else "−") + euros(abs(v)))}),
        width="stretch",
    )

with st.expander("How reliable is this estimate?"):
    st.markdown(
        """
- Tested on 693 sales of 2025 that the model had never seen: **typical error 25 %**,
  and **1 house in 3** estimated within ±15 %.
- The data contains no information on condition, energy rating or renovation needs:
  this is the main source of error.
- Very cheap houses (often to renovate) tend to be overestimated, very expensive ones underestimated.
- This is not a professional appraisal.
"""
    )
