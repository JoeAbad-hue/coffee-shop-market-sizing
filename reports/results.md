# Results (simulated, fictitious counties)

900 counties; 524 with population of 20,000 or more.

## Shortlist: P(room for one more shop) of at least 80%, ranked by the pessimistic (10th percentile) headroom

|   fips | county              | state   |   population |   median_hh_income |   coffee_shops |   capacity_p50 |   headroom_p10 |   headroom_p50 |   headroom_p90 |   p_room_for_one |   benchmark_shops |
|-------:|:--------------------|:--------|-------------:|-------------------:|---------------:|---------------:|---------------:|---------------:|---------------:|-----------------:|------------------:|
|  91220 | Fallowmont County   | ST-J    |       264297 |              60900 |             21 |          44.19 |          10.37 |          23.19 |          41.4  |             0.99 |             56.79 |
|  94289 | Redfield County     | ST-A    |       138366 |              56500 |              9 |          24.06 |           8.2  |          15.06 |          24.79 |             1    |             28.26 |
|  96289 | Yarrowhaven County  | ST-A    |       142714 |              42100 |             14 |          25.87 |           4.17 |          11.87 |          22.98 |             0.97 |             29.52 |
|  93013 | Junipercrest County | ST-C    |        47158 |              65200 |              3 |           9.23 |           3.61 |           6.23 |           9.98 |             1    |             10.15 |
|  92271 | Juniperbrook County | ST-F    |       236073 |              76100 |             38 |          58.25 |           3.39 |          20.25 |          44.39 |             0.93 |             71.37 |
|  93115 | Lindenfield County  | ST-J    |        58370 |              75300 |              6 |          13.11 |           3.38 |           7.11 |          12.44 |             0.99 |             15.56 |
|  94265 | Quarrydale County   | ST-J    |        80940 |              58500 |              7 |          14.24 |           3.07 |           7.24 |          13.01 |             0.98 |             15.81 |
|  90244 | Cedarport County    | ST-K    |        39082 |              79300 |              1 |           5.6  |           3.01 |           4.6  |           6.81 |             1    |              7.09 |
|  97220 | Copperford County   | ST-K    |        78050 |              47000 |              4 |           9.96 |           2.98 |           5.96 |          10.04 |             0.99 |             11.12 |
|  98055 | Dunmoreport County  | ST-F    |        38866 |              59100 |              1 |           5.49 |           2.94 |           4.49 |           6.7  |             1    |              6.51 |
|  92016 | Graniteport County  | ST-D    |        67428 |              53900 |              3 |           8.2  |           2.89 |           5.2  |           8.5  |             1    |             10.13 |
|  97229 | Copperwood County   | ST-F    |        51593 |              63300 |              4 |           9.61 |           2.88 |           5.61 |           9.5  |             0.99 |             11.18 |
|  96100 | Valemont County     | ST-C    |        76087 |              47700 |              4 |           9.64 |           2.86 |           5.64 |           9.57 |             0.99 |             10.94 |
|  95040 | Redmont County      | ST-D    |        50980 |              48500 |              2 |           6.88 |           2.86 |           4.88 |           7.72 |             1    |              7.68 |
|  95067 | Redview County      | ST-B    |        33551 |              77500 |              2 |           6.79 |           2.86 |           4.79 |           7.52 |             1    |              7.99 |

## Checks

- The top-down model and a negative binomial benchmark of 'shops in similar counties' rank counties' supply gaps with a Spearman correlation of 1.00.
- 31% of eligible counties truly have room for another shop (simulated truth).
- Against the simulated truth, 100% of the shortlist really has room for another shop. The 15 counties with the fewest shops per 10,000 people score 93%.
