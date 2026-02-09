import pandas as pd
from datetime import timedelta
import numpy as np

BACKTEST_COLS = [
    "sales_quantity",
    "forecast",
    "InventoryStart",
    "InventoryEnd",
    "DemandFulfilled",
    "LostSales",
    "AvgAgeDays",
    "OldestItemDays",
    "EstimatedCost",
    "EstimatedProfit",
    # "OrderPlaced",
    # "OrderReceived",
    # "ShrinkQty",
    # "ProjectedShrinkQty",
]


def backtest_key(
    key_df: pd.DataFrame,
    baseline_forecast_col_name: str = "rolling_mean_7",
    forecast_col_name: str = "forecast",  # forecast, final_forecasted_sales
) -> pd.DataFrame:

    # Assume Initial Inventory = 5 * forecast on the first day
    initial_inventory = key_df[baseline_forecast_col_name].values[0] * 5
    inventory_cost = key_df["inventory_cost_per_unit_day"].values[0]
    profit_margin = key_df["profit_margin_per_unit"].values[0]

    start_backtest_date = key_df["date"].min()
    end_backtest_date = key_df["date"].max()

    test_date_idx = pd.date_range(
        start=start_backtest_date, end=end_backtest_date, freq="D"
    )

    backtest_df = pd.DataFrame(index=test_date_idx, columns=BACKTEST_COLS)

    # Initialize inventory batches FIFO
    inventory_batches = []
    inventory_batches.append(
        {
            "quantity": initial_inventory,
            "received_date": start_backtest_date,
            "shelf_life": None,
            "batch_id": "initial",
        }
    )

    # Prepare known data
    backtest_df["sales_quantity"] = key_df["sales_quantity"].values
    backtest_df["forecast"] = key_df[forecast_col_name].values
    backtest_df.loc[start_backtest_date, "InventoryStart"] = initial_inventory

    # Iterate through each date
    for date in backtest_df.index:
        inventory_start = backtest_df.loc[date, "InventoryStart"]
        incoming_orders = backtest_df.loc[date, "forecast"]
        sales_quantity = backtest_df.loc[date, "sales_quantity"]

        # print(f"Processing date: {date}, Inventory Start: {inventory_start}, Sales Quantity: {sales_quantity}, Incoming Orders: {incoming_orders}")

        # Calculate inventory end
        # Assume Incoming Orders Received(forecast) at the end of the day
        inventory_end, demand_fulfilled, lost_sales, inventory_batches = (
            cal_inventory_logic(
                date,
                inventory_start,
                sales_quantity,
                incoming_orders,
                inventory_batches,
            )
        )

        # Calculate inventory metrics
        avg_age_days, oldest_item_days = cal_inventory_metrics(date, inventory_batches)

        estimated_cost, estimated_profit = cal_cost_profit_metrics(
            inventory_end,
            demand_fulfilled,
            lost_sales,
            inventory_cost,
            profit_margin,
        )

        # Update backtest_df
        if date + timedelta(days=1) in backtest_df.index:

            # Assume Incoming Orders Received from forecast ready at the start of the next day
            backtest_df.loc[date + timedelta(days=1), "InventoryStart"] = (
                inventory_end + incoming_orders
            )
        backtest_df.loc[date, "InventoryEnd"] = inventory_end
        backtest_df.loc[date, "DemandFulfilled"] = demand_fulfilled
        backtest_df.loc[date, "LostSales"] = lost_sales
        backtest_df.loc[date, "AvgAgeDays"] = avg_age_days
        backtest_df.loc[date, "OldestItemDays"] = oldest_item_days

        backtest_df.loc[date, "EstimatedCost"] = estimated_cost
        backtest_df.loc[date, "EstimatedProfit"] = estimated_profit

    return backtest_df


def summary_backtest_metrics_by_key(backtest_df: pd.DataFrame):
    total_demand = backtest_df["sales_quantity"].sum()
    total_demand_fulfilled = backtest_df["DemandFulfilled"].sum()
    total_lost_sales = backtest_df["LostSales"].sum()
    sla = total_demand_fulfilled / total_demand * 100 if total_demand > 0 else 0
    mean_inventory_level = backtest_df["InventoryEnd"].mean()
    max_inventory_level = backtest_df["InventoryEnd"].max()
    avg_age_days = backtest_df["AvgAgeDays"].mean()
    max_age_days = backtest_df["OldestItemDays"].max()
    total_estimated_cost = backtest_df["EstimatedCost"].sum()
    total_estimated_profit = backtest_df["EstimatedProfit"].sum()
    total_net_profit = total_estimated_profit - total_estimated_cost

    return [
        total_demand,
        total_demand_fulfilled,
        total_lost_sales,
        sla,
        mean_inventory_level,
        max_inventory_level,
        avg_age_days,
        max_age_days,
        total_estimated_cost,
        total_estimated_profit,
        total_net_profit,
        # backtest_df,
    ]


def cal_inventory_logic(
    date, inventory_start, sales_quantity, incoming_orders, inventory_batches
):
    """
    inventory_batches: list of dict, each dict format:
    {
        "quantity": initial_inventory,
        "received_date": start_backtest_date,
        "shelf_life": None,
        "batch_id": "initial",
    }
    """
    # Fulfill Demand
    if inventory_start >= sales_quantity:
        demand_fulfilled = sales_quantity
        lost_sales = 0
    else:
        demand_fulfilled = inventory_start
        lost_sales = sales_quantity - inventory_start

    # Update inventory batches after fulfilling demand
    remaining_demand = demand_fulfilled

    # Add incoming orders at the start of the day
    inventory_batches = add_incoming_orders(date, inventory_batches, incoming_orders)

    updated_batches = []

    for batch in inventory_batches:
        if remaining_demand <= 0:
            updated_batches.append(batch)
            continue
        if batch["quantity"] <= remaining_demand:
            remaining_demand -= batch["quantity"]
            batch["quantity"] = 0
        else:
            batch["quantity"] -= remaining_demand
            remaining_demand = 0
        if batch["quantity"] > 0:
            updated_batches.append(batch)

    # Calculate Inventory End
    inventory_end = sum([batch["quantity"] for batch in updated_batches])

    # print(f"Date: {date}, Inventory Start: {inventory_start}, Sales: {sales_quantity}, Incoming Orders: {incoming_orders}, Inventory End: {inventory_end}, Demand Fulfilled: {demand_fulfilled}, Lost Sales: {lost_sales}")

    return (inventory_end, demand_fulfilled, lost_sales, updated_batches)


def add_incoming_orders(date, inventory_batches, incoming_orders):
    if incoming_orders > 0:
        inventory_batches.append(
            {
                "quantity": incoming_orders,
                "received_date": date,
                "shelf_life": None,
                "batch_id": f"order_{date.strftime('%Y%m%d')}",
            }
        )

    return inventory_batches


def cal_inventory_metrics(date, inventory_batches):
    # Calculate Avg Age Days and Oldest Item Days
    total_inventory = sum([batch["quantity"] for batch in inventory_batches])

    if total_inventory == 0:
        avg_age_days = np.nan
        oldest_item_days = np.nan
    else:
        total_age = sum(
            [
                (date - batch["received_date"]).days * batch["quantity"]
                for batch in inventory_batches
            ]
        )
        avg_age_days = total_age / total_inventory
        oldest_item_days = max(
            [(date - batch["received_date"]).days for batch in inventory_batches]
        )

    return avg_age_days, oldest_item_days


def cal_cost_profit_metrics(
    inventory_end,
    demand_fulfilled,
    lost_sales,
    inventory_cost,
    profit_margin,
):
    estimated_cost = estimated_profit = 0

    # Cost -> Inventory holding cost + Lost sales cost
    if inventory_end >= 0:
        estimated_cost += inventory_end * inventory_cost
    if lost_sales > 0:
        estimated_cost += lost_sales * profit_margin

    # Profit -> Revenue from fulfilled sales
    estimated_profit += demand_fulfilled * profit_margin

    return estimated_cost, estimated_profit
