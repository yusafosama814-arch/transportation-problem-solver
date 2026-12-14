
#     py -m streamlit run or_3.py

import math
import streamlit as st
st.set_page_config(page_title="Transportation Problem Solver", page_icon="📦", layout="wide")


FACTORIES = {
    "EIPICO - 10th of Ramadan": (30.29, 31.75, 500),
    "Napco Pharma - 10th of Ramadan": (30.30, 31.76, 300),
    "Amoun - Obour City": (30.23, 31.48, 400),
    "Hi Pharm - Obour City": (30.22, 31.47, 300),
    "Rameda - 6th of October City": (29.96, 30.92, 400),
    "SEDICO - 6th of October City": (29.95, 30.91, 300),
    "October Pharma - 6th of October City": (29.97, 30.93, 300),
    "Global Napi - 6th of October City": (29.96, 30.90, 300),
    "Pharco - Borg El-Arab (Alexandria)": (30.90, 29.60, 370),
}

HOSPITALS = {
    "Qasr Al-Ainy (Cairo Univ.) - Cairo": (30.031, 31.229, 250),
    "Ain Shams Univ. Hospitals - Cairo": (30.075, 31.283, 250),
    "Al-Hussein Univ. Hospital (Al-Azhar) - Cairo": (30.048, 31.263, 150),
    "Children's Cancer Hospital 57357 - Cairo": (30.023, 31.233, 100),
    "National Heart Institute - Giza": (30.070, 31.210, 100),
    "Maadi Armed Forces Medical Complex - Cairo": (29.960, 31.250, 120),
    "Dar Al Fouad - 6th of October": (29.993, 30.944, 80),
    "Benha Univ. Hospital - Qalyubia": (30.466, 31.185, 100),
    "Alexandria Main Univ. Hospital - Alexandria": (31.200, 29.910, 200),
    "Damanhour National Medical Institute - Beheira": (31.040, 30.470, 80),
    "Tanta Univ. Hospitals - Gharbia": (30.792, 31.002, 200),
    "Mansoura Univ. Hospitals - Dakahlia": (31.041, 31.379, 220),
    "Zagazig Univ. Hospitals - Sharqia": (30.587, 31.502, 150),
    "Kafr El-Sheikh Univ. Hospital - Kafr El-Sheikh": (31.110, 30.940, 100),
    "Menoufia Univ. Hospitals - Shebin El-Kom": (30.560, 31.010, 140),
    "Al-Azhar Univ. Hospital - Damietta": (31.420, 31.810, 80),
    "Port Said Univ. Hospital - Port Said": (31.260, 32.300, 80),
    "Suez Canal Univ. Hospital - Ismailia": (30.620, 32.270, 120),
    "Suez General Hospital - Suez": (29.970, 32.550, 70),
    "North Sinai Univ. Hospital - Arish": (31.130, 33.800, 60),
    "Fayoum Univ. Hospital - Fayoum": (29.310, 30.840, 110),
    "Beni-Suef Univ. Hospital - Beni-Suef": (29.070, 31.090, 100),
    "Minia Univ. Hospital - Minya": (28.110, 30.750, 140),
    "Assiut Univ. Hospital - Assiut": (27.180, 31.170, 200),
    "Sohag Univ. Hospital - Sohag": (26.560, 31.690, 140),
    "Qena Univ. Hospital - Qena": (26.160, 32.720, 100),
    "Aswan Univ. Hospital - Aswan": (24.090, 32.900, 90),
    "Aswan Heart Centre - Aswan": (24.089, 32.890, 50),
    "Hurghada General Hospital - Red Sea": (27.260, 33.810, 60),
    "Marsa Matrouh General Hospital - Matrouh": (31.350, 27.240, 50),
}

LECTURE_COSTS = [[8, 6, 10, 9], [9, 12, 13, 7], [14, 9, 16, 5]]
LECTURE_SUPPLY = [35, 50, 40]
LECTURE_DEMAND = [45, 20, 30, 30]

EARTH_RADIUS_KM = 6371


def straight_line_km(place_a, place_b):
    lat_a = math.radians(place_a[0])
    lon_a = math.radians(place_a[1])
    lat_b = math.radians(place_b[0])
    lon_b = math.radians(place_b[1])

    half_chord = (math.sin((lat_b - lat_a) / 2) ** 2
                  + math.cos(lat_a) * math.cos(lat_b) * math.sin((lon_b - lon_a) / 2) ** 2)
    return EARTH_RADIUS_KM * 2 * math.asin(math.sqrt(half_chord))

def unit_cost(km, road_factor, cost_per_km, handling_cost):
    cost = round(km * road_factor * cost_per_km + handling_cost)
    if cost < 1:
        cost = 1
    return cost

def total_cost(plan, costs):
    total = 0
    for row in range(len(plan)):
        for col in range(len(plan[row])):
            total = total + plan[row][col] * costs[row][col]
    return total

def make_empty_plan(num_rows, num_cols):
    plan = []
    for row in range(num_rows):
        plan.append([0] * num_cols)
    return plan

def short_name(full_name):
    return full_name.split(" - ")[0]

def make_unique(names):
    result = []
    for name in names:
        new_name = name
        number = 2
        while new_name in result:
            new_name = f"{name} ({number})"
            number = number + 1
        result.append(new_name)
    return result

def ship(plan, supply_left, demand_left, row, col):
    amount = min(supply_left[row], demand_left[col])
    plan[row][col] = amount
    supply_left[row] = supply_left[row] - amount
    demand_left[col] = demand_left[col] - amount
    return amount

def cheapest_cell(costs, rows, cols):
    best_cell = None
    best_cost = None
    for row in rows:
        for col in cols:
            if best_cost is None or costs[row][col] < best_cost:
                best_cost = costs[row][col]
                best_cell = (row, col)
    return best_cell


def north_west_corner(supply, demand):
    supply_left = list(supply)
    demand_left = list(demand)
    plan = make_empty_plan(len(supply), len(demand))
    steps = []

    row = 0
    col = 0
    while row < len(supply) and col < len(demand):
        amount = ship(plan, supply_left, demand_left, row, col)
        steps.append({"cell": (row, col), "amount": amount, "rule": "north-west corner of the remaining table"})

        if supply_left[row] == 0:
            row = row + 1
        else:
            col = col + 1 
    return plan, steps


def least_cost_method(supply, demand, costs):
    supply_left = list(supply)
    demand_left = list(demand)
    plan = make_empty_plan(len(supply), len(demand))
    steps = []

    open_rows = []
    for row in range(len(supply)):
        if supply_left[row] > 0:
            open_rows.append(row)
    open_cols = []
    for col in range(len(demand)):
        if demand_left[col] > 0:
            open_cols.append(col)

    while len(open_rows) > 0 and len(open_cols) > 0:
        row, col = cheapest_cell(costs, open_rows, open_cols)
        amount = ship(plan, supply_left, demand_left, row, col)
        steps.append({"cell": (row, col), "amount": amount, "rule": "cheapest open cell"})

        if supply_left[row] == 0:
            open_rows.remove(row)
        if demand_left[col] == 0:
            open_cols.remove(col)
    return plan, steps



def penalty(cost_list):

    ordered = sorted(cost_list)
    if len(ordered) == 1:
        return ordered[0]
    return ordered[1] - ordered[0]



def vam_choose_cell(costs, open_rows, open_cols):
    if len(open_rows) == 1 or len(open_cols) == 1:
        return cheapest_cell(costs, open_rows, open_cols), None, None, None

    best_penalty = -1
    best_cheapest = None
    best_cell = None
    best_kind = None
    best_index = None

    for row in open_rows:
        row_costs = []
        for col in open_cols:
            row_costs.append(costs[row][col])
        row_penalty = penalty(row_costs)
        row_cheapest = min(row_costs)

        if row_penalty > best_penalty or (row_penalty == best_penalty and row_cheapest < best_cheapest):
            best_penalty = row_penalty
            best_cheapest = row_cheapest
            best_cell = cheapest_cell(costs, [row], open_cols)
            best_kind = "row"
            best_index = row

    for col in open_cols:
        col_costs = []
        for row in open_rows:
            col_costs.append(costs[row][col])
        col_penalty = penalty(col_costs)
        col_cheapest = min(col_costs)
        if col_penalty > best_penalty or (col_penalty == best_penalty and col_cheapest < best_cheapest):
            best_penalty = col_penalty
            best_cheapest = col_cheapest
            best_cell = cheapest_cell(costs, open_rows, [col])
            best_kind = "col"
            best_index = col

    return best_cell, best_kind, best_index, best_penalty


def vogel_approximation(supply, demand, costs):
    supply_left = list(supply)
    demand_left = list(demand)
    plan = make_empty_plan(len(supply), len(demand))
    open_rows = list(range(len(supply)))
    open_cols = list(range(len(demand)))
    steps = []

    while len(open_rows) > 0 and len(open_cols) > 0:
        cell, kind, index, biggest = vam_choose_cell(costs, open_rows, open_cols)
        row, col = cell
        amount = ship(plan, supply_left, demand_left, row, col)
        steps.append({"cell": (row, col), "amount": amount, "rule": "vam",
                      "kind": kind, "index": index, "penalty": biggest})

        if supply_left[row] == 0:
            open_rows.remove(row)
        else:
            open_cols.remove(col)
    return plan, steps


def describe_step(number, step, row_names, col_names, costs):
    row, col = step["cell"]
    text = (f"Step {number}: send **{step['amount']:,}** from {row_names[row]} "
            f"to {col_names[col]} (unit cost {costs[row][col]})")

    if step["rule"] != "vam":
        return text + "  -  " + step["rule"]

    if step["kind"] is None:
        return text + "  -  only one row/column is left, so use the cheapest cell"

    if step["kind"] == "row":
        line_name = row_names[step["index"]]
    else:
        line_name = col_names[step["index"]]
    return text + f"  -  biggest penalty = {step['penalty']} ({line_name})"


def cost_formula(plan, costs):
    parts = []
    for row in range(len(plan)):
        for col in range(len(plan[row])):
            if plan[row][col] > 0:
                parts.append(f"{costs[row][col]} × {plan[row][col]:,}")
    return " + ".join(parts) + f" = ${total_cost(plan, costs):,}"


def ask_for_places(title, question, label, data, defaults):
    st.header(title)
    chosen = st.multiselect(label, list(data), default=defaults)

    amounts = []
    if len(chosen) > 0:
        st.write(question)
        columns = st.columns(3)
        for position, name in enumerate(chosen):
            box = columns[position % 3].number_input(
                short_name(name),
                min_value=0,
                value=data[name][2],
                step=10,
                key=title + name,
            )
            amounts.append(box)
    return chosen, amounts


def ask_for_cost_settings():
    st.header("3. Shipping cost")
    st.latex(r"\text{Unit cost} = (\text{distance} \times \text{road factor}) \times \text{cost per km}"
             r" + \text{handling cost}")
    st.markdown(
        "**distance** = straight-line distance between the factory and the hospital (km)  \n"
        "**road factor** = roads are not straight. 1.3 means the road is 30% longer than the straight line  \n"
        "**cost per km** = dollars to carry one box for one km  \n"
        "**handling cost** = fixed dollars per box for loading and unloading"
    )
    columns = st.columns(3)
    road_factor = columns[0].number_input(
        "Road factor", min_value=1.0, value=1.3, step=0.1,
        help="Road length divided by straight-line length.")
    cost_per_km = columns[1].number_input(
        "Cost per box per km ($)", min_value=0.01, value=0.05, step=0.01,
        help="Dollars needed to carry ONE box for ONE kilometer.")
    handling_cost = columns[2].number_input(
        "Handling cost per box ($)", min_value=0, value=1, step=1,
        help="Fixed dollars per box for loading and unloading.")
    return road_factor, cost_per_km, handling_cost


def build_cost_table(factory_names, hospital_names, road_factor, cost_per_km, handling_cost):
    cost_table = []
    for factory in factory_names:
        cost_row = []
        for hospital in hospital_names:
            km = straight_line_km(FACTORIES[factory], HOSPITALS[hospital])
            cost_row.append(unit_cost(km, road_factor, cost_per_km, handling_cost))
        cost_table.append(cost_row)
    return cost_table


def ask_for_custom_table():
    st.header("1. Your problem")
    columns = st.columns(4)
    num_rows = columns[0].number_input("Number of supply points", min_value=1, max_value=15, value=3, step=1)
    num_cols = columns[1].number_input("Number of demand points", min_value=1, max_value=15, value=4, step=1)
    row_word = columns[2].text_input("Name of a supply point", value="Plant")
    col_word = columns[3].text_input("Name of a demand point", value="City")
    st.caption("Fill the table: unit costs in the middle, the supply on the right and the demand in the last row.")


    table = []
    for i in range(num_rows):
        row = {"Name": f"{row_word} {i + 1}"}
        for j in range(num_cols):
            if i < 3 and j < 4:
                row[f"D{j + 1}"] = LECTURE_COSTS[i][j]
            else:
                row[f"D{j + 1}"] = 0
        if i < 3:
            row["Supply"] = LECTURE_SUPPLY[i]
        else:
            row["Supply"] = 0
        table.append(row)

    demand_row = {"Name": "Demand"}
    for j in range(num_cols):
        if j < 4:
            demand_row[f"D{j + 1}"] = LECTURE_DEMAND[j]
        else:
            demand_row[f"D{j + 1}"] = 0
    demand_row["Supply"] = None
    table.append(demand_row)

   
    settings = {"Name": st.column_config.TextColumn("From \\ To")}
    for j in range(num_cols):
        title = f"{col_word} {j + 1}"
        settings[f"D{j + 1}"] = st.column_config.NumberColumn(title, min_value=0, step=1, format="%d")
    settings["Supply"] = st.column_config.NumberColumn("Supply", min_value=0, step=1, format="%d")

    edited = st.data_editor(table, column_config=settings, hide_index=True, width="stretch",
                            key=f"custom_{num_rows}_{num_cols}")


    row_names = []
    supply = []
    costs = []
    for i in range(num_rows):
        row_names.append(str(edited[i]["Name"]))
        supply.append(int(edited[i]["Supply"] or 0))
        cost_row = []
        for j in range(num_cols):
            cost_row.append(int(edited[i][f"D{j + 1}"] or 0))
        costs.append(cost_row)

    col_names = []
    demand = []
    for j in range(num_cols):
        col_names.append(f"{col_word} {j + 1}")
        demand.append(int(edited[num_rows][f"D{j + 1}"] or 0))

    return make_unique(row_names), make_unique(col_names), supply, demand, costs



def check_balance(supply, demand):

    columns = st.columns(2)
    columns[0].metric("Total supply", f"{sum(supply):,}")
    columns[1].metric("Total demand", f"{sum(demand):,}")

    if sum(supply) == sum(demand):
        st.success("Balanced: total supply = total demand")
        return True

    difference = abs(sum(supply) - sum(demand))
    if sum(supply) > sum(demand):
        st.error(f"Not balanced: supply is {difference:,} MORE than demand. "
                 "Change the numbers until both totals are equal.")
    else:
        st.error(f"Not balanced: demand is {difference:,} MORE than supply. "
                 "Change the numbers until both totals are equal.")
    return False


def transport_table(numbers, row_names, col_names, supply, demand, blank_zero=False):
    rows = []
    for r in range(len(row_names)):
        row = {"From \\ To": row_names[r]}
        for c in range(len(col_names)):
            if blank_zero and numbers[r][c] == 0:
                row[col_names[c]] = "-"
            else:
                row[col_names[c]] = f"{numbers[r][c]:,}"
        row["Supply"] = f"{supply[r]:,}"
        rows.append(row)

    demand_row = {"From \\ To": "Demand"}
    for c in range(len(col_names)):
        demand_row[col_names[c]] = f"{demand[c]:,}"
    demand_row["Supply"] = f"{sum(supply):,}"
    rows.append(demand_row)
    return rows


def shipments_list(plan, row_names, col_names, costs):
    shipments = []
    for r in range(len(row_names)):
        for c in range(len(col_names)):
            if plan[r][c] > 0:
                shipments.append({
                    "From": row_names[r],
                    "To": col_names[c],
                    "Amount": plan[r][c],
                    "Unit cost ($)": costs[r][c],
                    "Route cost ($)": plan[r][c] * costs[r][c],
                })
    return shipments



def show_results(supply, demand, costs, row_names, col_names):
    results = {
        "North-West Corner": north_west_corner(supply, demand),
        "Least Cost Method": least_cost_method(supply, demand, costs),
        "Vogel's Approximation (VAM)": vogel_approximation(supply, demand, costs),
    }


    method_costs = {}
    for name in results:
        plan = results[name][0]
        method_costs[name] = total_cost(plan, costs)


    best_cost = min(method_costs.values())
    worst_cost = max(method_costs.values())
    best_methods = []
    for name in results:
        if method_costs[name] == best_cost:
            best_methods.append(name)



    st.header("Result")
    if len(best_methods) == 1:
        st.success(f"Best method for this problem: **{best_methods[0]}**  |  total cost = ${best_cost:,}")
    else:
        st.success(f"Best methods (tie): **{' and '.join(best_methods)}**  |  total cost = ${best_cost:,}")
    if worst_cost > best_cost:
        saving = worst_cost - best_cost
        st.caption(f"The best method is ${saving:,} cheaper than the most expensive one "
                   f"({100 * saving / worst_cost:.1f}%).")



    columns = st.columns(3)
    for position, name in enumerate(results):
        extra = method_costs[name] - best_cost
        if extra == 0:
            columns[position].metric(name, f"${method_costs[name]:,}", "Best", delta_color="normal")
        else:
            columns[position].metric(name, f"${method_costs[name]:,}", f"+${extra:,}", delta_color="inverse")
    st.bar_chart(method_costs, horizontal=True)


    st.subheader("Solution of each method")
    tabs = st.tabs(list(results))
    for tab, name in zip(tabs, results):
        plan, steps = results[name]
        with tab:
            st.markdown("**Initial basic feasible solution** ( - = nothing is sent on this route)")
            table = transport_table(plan, row_names, col_names, supply, demand, blank_zero=True)
            st.dataframe(table, hide_index=True, width="stretch")

            st.markdown("**Total cost**")
            st.code(cost_formula(plan, costs), language=None)

            with st.expander("How the method reached this plan (step by step)"):
                for number, step in enumerate(steps, start=1):
                    st.markdown(describe_step(number, step, row_names, col_names, costs))

            with st.expander("Who sends to whom"):
                st.dataframe(shipments_list(plan, row_names, col_names, costs), hide_index=True, width="stretch")


st.title("📦 Transportation Problem Solver")

mode = st.radio(
    "What do you want to solve?",
    ["Egypt medical supply (factories to hospitals)", "Custom problem (any supply and demand)"],
    horizontal=True,
)


if mode.startswith("Egypt"):
    factory_names, supply = ask_for_places(
        "1. Supply: pharmaceutical factories",
        "How many boxes can each factory supply?",
        "Choose the factories",
        FACTORIES,
        ["EIPICO - 10th of Ramadan", "Amoun - Obour City", "Pharco - Borg El-Arab (Alexandria)"],
    )

    hospital_names, demand = ask_for_places(
        "2. Demand: hospitals",
        "How many boxes does each hospital need?",
        "Choose the hospitals",
        HOSPITALS,
        [
            "Tanta Univ. Hospitals - Gharbia",
            "Qasr Al-Ainy (Cairo Univ.) - Cairo",
            "Ain Shams Univ. Hospitals - Cairo",
            "Alexandria Main Univ. Hospital - Alexandria",
            "Mansoura Univ. Hospitals - Dakahlia",
            "Zagazig Univ. Hospitals - Sharqia",
        ],
    )
    if len(factory_names) == 0 or len(hospital_names) == 0:
        st.warning("Choose at least one factory and one hospital.")
        st.stop()

    road_factor, cost_per_km, handling_cost = ask_for_cost_settings()
    costs = build_cost_table(factory_names, hospital_names, road_factor, cost_per_km, handling_cost)
    row_names = make_unique([short_name(name) for name in factory_names])
    col_names = make_unique([short_name(name) for name in hospital_names])


    st.subheader("Unit cost table ($ per box)")
    st.dataframe(transport_table(costs, row_names, col_names, supply, demand), hide_index=True, width="stretch")
else:
    row_names, col_names, supply, demand, costs = ask_for_custom_table()


is_balanced = check_balance(supply, demand)
if sum(supply) == 0:
    st.warning("The total supply must be bigger than zero.")
elif is_balanced:
    if st.button("Solve with the 3 methods", type="primary", width="stretch"):
        st.session_state["solved"] = mode  # remember in which mode the user pressed Solve
    if st.session_state.get("solved") == mode:
        st.divider()
        show_results(supply, demand, costs, row_names, col_names)

else:
    st.session_state["solved"] = None
    st.warning("Make supply equal to demand to enable the Solve button.")
