<<<<<<< HEAD
=======
## 📊 Interactive Power BI Dashboard 

An interactive 3-page business intelligence report built in **Microsoft Power BI Desktop** to analyze Brazilian e-commerce sales, logistics bottlenecks, and seller/product performance.

### 1. Data Model & Custom Theme

* **Star Schema Architecture:** Built on `Fact_Orders` connected via 1-to-many relationships to five dimension tables: `Dim_Date`, `Dim_Time`, `Dim_Customer`, `Dim_Seller`, and `Dim_Product`.
* **Brazil States Lookup Table (`Brazil_States`):** Created a dedicated state mapping table (27 Brazilian states + Federal District) linking two-letter state abbreviations (`customer_state`, e.g., `SP`, `RJ`, `AL`, `MA`) to their full official names (`Full_State_Name` / `Full_State_Brazil`, e.g., `"Alagoas, Brazil"`) and related to `Dim_Customer` (1-to-many) to ensure accurate geocoding on Azure Map without international collisions.
* **Custom Theme (`06_dashboards/olist_full_auto_theme.json`):** Styled with a custom Dark Navy & Cyan JSON theme featuring unified KPI cards, dark backgrounds, high-contrast cyan data bars, and global cross-filtering slicers (`Year` and `Customer State`).

---

### 2. DAX Measures & Geographic Mapping

#### Geographic Disambiguation (`Dim_Customer` / `Brazil_States`)

To ensure **Azure Map** accurately geocodes Brazilian states within Brazil (categorized as *State or Province* under Data Category), state codes were mapped to full state names with country context:

```dax
Full_State_Brazil = RELATED(Brazil_States[Full_State_Name]) & ", Brazil"
```
*(Or via calculated column disambiguation: `Full_State_Brazil = Dim_Customer[customer_state] & ", Brazil"`)*

### Geographic Disambiguation (`Full_State_Brazil`)

To prevent Brazilian 2-letter state codes (such as `AL`, `PA`, and `MA`) from colliding with U.S. state abbreviations in Azure Maps, a calculated column **`Full_State_Brazil`** was created in `Dim_Customer` (and categorized as *State or Province*) to map each code to its full Brazilian state name:

```dax
Full_State_Brazil = 
SWITCH(
    Dim_Customer[customer_state],
    "AC", "Acre, Brazil",
    "AL", "Alagoas, Brazil",
    "AP", "Amapá, Brazil",
    "AM", "Amazonas, Brazil",
    "BA", "Bahia, Brazil",
    "CE", "Ceará, Brazil",
    "DF", "Distrito Federal, Brazil",
    "ES", "Espírito Santo, Brazil",
    "GO", "Goiás, Brazil",
    "MA", "Maranhão, Brazil",
    "MT", "Mato Grosso, Brazil",
    "MS", "Mato Grosso do Sul, Brazil",
    "MG", "Minas Gerais, Brazil",
    "PA", "Pará, Brazil",
    "PB", "Paraíba, Brazil",
    "PR", "Paraná, Brazil",
    "PE", "Pernambuco, Brazil",
    "PI", "Piauí, Brazil",
    "RJ", "Rio de Janeiro, Brazil",
    "RN", "Rio Grande do Norte, Brazil",
    "RS", "Rio Grande do Sul, Brazil",
    "RO", "Rondônia, Brazil",
    "RR", "Roraima, Brazil",
    "SC", "Santa Catarina, Brazil",
    "SP", "São Paulo, Brazil",
    "SE", "Sergipe, Brazil",
    "TO", "Tocantins, Brazil",
    Dim_Customer[customer_state] & ", Brazil"
)
```

#### Core Metrics (`_Measures` Table)

All core KPIs were centralized in a dedicated `_Measures` table:

```dax
Total Orders = DISTINCTCOUNT(Fact_Orders[order_id])

Total Revenue = SUM(Fact_Orders[total_order_value])

AOV = DIVIDE([Total Revenue], [Total Orders], 0)

Late Orders = CALCULATE([Total Orders], Fact_Orders[is_late] = 1)

Late Rate = DIVIDE([Late Orders], [Total Orders], 0)

Avg Delivery Days = AVERAGE(Fact_Orders[delivery_days])

Avg Review Score = AVERAGE(Fact_Orders[review_score])

Active Sellers = DISTINCTCOUNT(Fact_Orders[seller_id])

Active Products = DISTINCTCOUNT(Fact_Orders[product_id])
```

---

### 3. Dashboard Pages & Key Insights

#### Page 1: Executive Overview

Provides a high-level snapshot of commercial performance and overall fulfillment efficiency:

* **KPI Cards:** **R$ 13.18M** Total Revenue | **96K** Total Orders | **137.00** Average Order Value (AOV) | **6.79%** Overall Late Delivery Rate (~7K late orders).
* **Monthly Revenue & Orders Trend (Line & Clustered Column Chart):** Tracks monthly revenue bars against order volume trends, revealing peak revenue in **May**, a sharp seasonal dip in **September–October**, and a **November** rebound.
* **Top 10 Categories by Revenue (Clustered Bar Chart):** Led by `health_beauty` (**R$ 1.23M**), `watches_gifts` (**R$ 1.16M**), and `bed_bath_table` (**R$ 1.02M**).

#### Page 2: Geographic Delays

Pinpoints regional logistics bottlenecks across Brazilian states:

* **KPI Cards:** **6.79%** Late Rate | **7K** Late Orders | **12.07** Avg Delivery Days | **4.16** Avg Review Score.
* **Late Delivery Rate by State (Azure Map):** Configured with `Full_State_Brazil` as **Location** and scaled by `[Late Rate]` in **Size** (bubble size) to visually highlight severe delay clusters in northern and northeastern regions compared to southern hubs.
* **Top 10 States by Late Delivery Rate (Clustered Bar Chart):** Ranks states by delay severity, led by **AL (21.46%)**, **MA (17.53%)**, and **SE (15.36%)**—more than triple the national average.

#### Page 3: Product & Seller Performance

Evaluates marketplace breadth and the impact of shipping speed on customer satisfaction:

* **KPI Cards:** **2.945K** Active Sellers | **32.079K** Active Products | **4.16** Avg Review Score | **12.07** Avg Delivery Days.
* **Delivery Speed vs. Customer Review Score by Category (Scatter Chart):** Plots `Avg Delivery Days` against `Avg Review Score` across categories, demonstrating a negative correlation where longer transit times lower customer ratings.
* **Top 10 Product Categories by Late Delivery Rate (Clustered Bar Chart):** Highlights fulfillment-sensitive categories led by `furniture_mattress_and_upholstery`, `home_comfort_2`, and `audio`.

---

## 4. Deliverables & How to Run
- **Interactive Report:** Open `06_dashboards/Olist_dashboard.pbix` in Power BI Desktop and use the top `year` and `customer_state` dropdown slicers on any page to filter metrics dynamically.
- **Dashboard Screenshots:** View the exported dashboard page captures in `06_dashboards/Images/` (`01_executive_overview.png`, `02_geographic_delays.png`, and `03_product_seller_performance.png`).
- **Theme File:** Reusable JSON theme stored at `06_dashboards/olist_full_auto_theme.json`.
>>>>>>> d80e37f96309c007b05a515d9d35f34e8a9b6b52
