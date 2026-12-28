# Interview presentation outline

Short slide outline with what I will say. Screenshots are in `assets/`.

1. **Title** - SupplyChainIQ: end-to-end sales analytics.
   Say: real UCI data, 1.07M rows, Python + PostgreSQL + ML,
   Power BI phase next.
2. **Business problem** - when to stock up, which customers matter,
   how big are returns, where is growth outside the UK?
3. **Data** - Online Retail II, Dec 2009-Dec 2011, wholesale giftware.
   Show data dictionary. Mention partial Decembers.
4. **Cleaning** - duplicates 34,335 dropped, cancellations flagged,
   non-product codes removed from sales, guest checkouts handled.
   Show notebook 01 report table.
5. **Database** - star schema diagram (`assets/data_model_diagram.png`),
   PK/FK, COPY load, validation: DB revenue = pandas revenue.
6. **EDA findings** - monthly trend chart, UK 85.5%, November peak,
   72% repeat customers, cancellations 3.65% of revenue.
7. **SQL answers** - 2-3 queries from `outputs/query_results.md`
   (top products, MoM growth with LAG, best product per year).
8. **Demand forecasting** - weekly units, time split, 4 models,
   Random Forest MAPE about 18%. Show forecast chart.
   Be honest about product-level difficulty.
9. **Segmentation** - RFM + K-Means, k=2 by silhouette:
   40% of customers = 88% of known-customer revenue. Actions per segment.
10. **Next steps** - Power BI dashboard on Windows (model/DAX ready),
    Christmas feature, customer-id capture fix.
11. **What I learned** - cleaning rules need business reasoning,
    validation catches silent errors, honest metrics beat pretty ones.
