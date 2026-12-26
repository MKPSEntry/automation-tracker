# Rebuilding the dashboard in Tableau Public

*Written in plain steps for someone with little Tableau experience. I could not test these steps in Tableau from the environment I built the project in, and menu names change between versions, so treat the guide as a good first route and adjust if a menu looks different.*

## Before you start
- **Use only the synthetic data.** Tableau Public makes everything you publish visible to anyone. Never publish your real tracker.
- Tableau Public Desktop is free. Download it from public.tableau.com, and create a free account if you want to publish.
- Files you need are in `data/tableau/`:
  - `improvements.csv` (one row per improvement)
  - `monthly_savings.csv` (one row per improvement per month it saves time)

## Step 1: Connect the data
1. Open Tableau Public. Under **Connect**, choose **Text file**.
2. Select `monthly_savings.csv`. It has team, type, status and confidence in every row, so one filter can control every chart.
3. Click **Sheet 1** at the bottom.

## Step 2: Make the date field
The month is saved as text such as `2026-03`. Turn it into a real date:
1. Click the small arrow next to the data pane's search box and choose **Create Calculated Field**.
2. Name it `Month date` and type: `DATEPARSE('yyyy-MM', [Month])`
3. Click OK.

## Step 3: Cumulative hours saved (Sheet 1)
1. Drag **Month date** to **Columns**. Right-click it and choose the **Month** option (not Month Year as a continuous part).
2. Drag **Hours Saved** to **Rows**.
3. Right-click the green **SUM(Hours Saved)** pill, then **Quick Table Calculation**, then **Running Total**.
4. Drag **Adjusted Hours Saved** onto the same chart (drop it on the left axis, not beside it). Both lines should share one axis.
5. Drag **Is Projected** to **Color** so past and projected months look different. Edit the aliases to "To date" and "Projected".
6. Rename the sheet **Cumulative hours**.

## Step 4: Hours by team (Sheet 2)
1. Add a new sheet. Drag **Team** to **Rows** and **Hours Saved** to **Columns**.
2. Drag **Confidence** to **Color**. Edit the colours so High is dark blue, Medium mid blue and Low light blue.
3. Because this file has one row per month, set the measure to show one month only: drag **Month** to **Filters**, choose **Month**, and tick a single month (for example December 2026).
4. Rename the sheet **Hours by team**.

## Step 5: Payback scatter (Sheet 3)
This sheet needs the other file.
1. Click **Data Source**, then **Add** (next to Connections) and choose `improvements.csv`.
2. On a new sheet, with `improvements.csv` selected, drag **Build Effort Hours** to **Columns** and **Hours Saved Per Month** to **Rows**.
3. Drag **Id** to **Detail** so each improvement is its own point.
4. Drag **Confidence** to **Color** and **Status** to **Shape**.
5. Right-click each axis, choose **Edit Axis**, then set **Scale** to **Logarithmic**.
6. Drag **Improvement** to **Tooltip** so hovering names the point.
7. Rename the sheet **Payback**.

## Step 6: Headline figures (Sheet 4)
1. In `improvements.csv`, create a calculated field called `Live hours`: `IF [Status] = 'Live' THEN [Hours Saved Per Month] END`
2. Drag it to **Text**. Do the same for **Adjusted Hours Per Month** with the same `IF`.
3. Rename the sheet **Headline**.

## Step 7: Put it together
1. Click **New Dashboard** (the icon beside the sheet tabs).
2. Drag the four sheets onto the page.
3. Add filters: on the Cumulative hours sheet, click the small arrow at the top right, choose **Filters**, and pick **Team**, **Status** and **Type**. Use **Apply to Worksheets** then **All Using This Data Source** so they control everything from `monthly_savings.csv`.
4. Add a text box at the top that says **Synthetic data. Hours saved are estimates.**
5. Add a note below the charts explaining the confidence weights: High 100%, Medium 75%, Low 50% (assumptions).

## Step 8: Publish
1. Choose **File**, then **Save to Tableau Public As...**
2. Sign in and give it a name.
3. Check the page that opens. Anyone with the link can now see it.

## Known differences from the HTML dashboard
- The HTML version recalculates the "pipeline" and table sections from the filters, which are more work to copy in Tableau, so they are optional.
- The payback guide lines (3, 6 and 12 months) can be added in Tableau as reference lines, but need extra set-up, so I left them out.
