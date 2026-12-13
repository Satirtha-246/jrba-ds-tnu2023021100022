# Checkout A/B Test Memo

**To:** Mr. Senthil Kumar  
**From:** Satirtha Singha

## 1. Question

Does the new one-page checkout increase the visitor conversion rate from the expected 4.0% baseline to 4.8%—a lift of 0.8 percentage points—compared with the old checkout?

## 2. Was the test fair and big enough?

The groups were close to an even split: 12,018 visitors were assigned to A and 11,982 to B. The SRM p-value of 0.8162 gives no sign of a meaningful allocation problem. The test also had enough visitors for its planned lift: both groups exceeded the target of 10,317 per group, with 80% power at a 5% significance level.

## 3. Results (a table)

| Measure                            |                           Result |
| ---------------------------------- | -------------------------------: |
| Users in A / B                     |                  12,018 / 11,982 |
| SRM p-value                        |                           0.8162 |
| Required sample per group          |                           10,317 |
| Conversion rate, A / B             |                    3.88% / 4.63% |
| Conversion lift (B − A)            |          +0.75 percentage points |
| 95% confidence interval for lift   | +0.24 to +1.27 percentage points |
| Conversion z / two-sided p-value   |                   2.896 / 0.0038 |
| Revenue per user, A / B            |              Rs 78.45 / Rs 81.56 |
| Welch p-value for revenue per user |                           0.5886 |

## 4. Segments

[Interpret the Android, Desktop, and iOS rows. Explain why the iOS result should not be judged by its unadjusted p-value alone, and report what the Bonferroni-adjusted value indicates.]

| Device  | Users A | Users B | Rate A | Rate B | Difference (points) | p-value | Bonferroni p-value |
| ------- | ------: | ------: | -----: | -----: | ------------------: | ------: | -----------------: |
| Android |   7,137 |   7,089 |  3.43% |  4.70% |               +1.26 |  0.0001 |             0.0003 |
| Desktop |   2,981 |   3,022 |  4.46% |  5.29% |               +0.83 |  0.1343 |             0.4029 |
| iOS     |   1,900 |   1,871 |  4.63% |  3.31% |               −1.32 |  0.0384 |             0.1152 |

## 5. Recommendation

- The new checkout (B) increased conversion from 3.88% to 4.63%, a +0.75 percentage-point lift. The 95% confidence interval is +0.24 to +1.27 points and the two-sided p-value is 0.0038, so the overall conversion result supports rolling B forward.
- The sample-ratio check is healthy (p = 0.8162), and each group exceeded the 10,317 users per group estimated for the planned 0.8-point lift.
- Revenue per user was Rs 3.11 higher in B (Rs 81.56 vs Rs 78.45), but the Welch p-value is 0.5886. Treat revenue impact as uncertain; conversion evidence alone does not establish higher revenue.
- A cautious recommendation is a staged rollout of B while monitoring revenue per user, order value, checkout errors, refunds/returns, and device-level performance. Android's adjusted result supports a lift; Desktop is inconclusive. Do not treat the apparent iOS drop as established evidence because its Bonferroni-adjusted p-value is 0.1152.

## 6. Limits

- The experiment ran for four weeks in August 2025. Results may not represent other seasons, campaigns, or future traffic, and the provided analysis does not establish long-term retention or customer lifetime value.
- The test was sized for an overall conversion lift, not for precise revenue effects or reliable conclusions within every device segment. Desktop has a relatively high adjusted p-value, and iOS's unadjusted p-value of 0.0384 rises to 0.1152 after correcting for three segment comparisons.
- Revenue per user is noisy here: the observed difference is +Rs 3.11, but p = 0.5886, so the experiment does not show a clear revenue improvement. The analysis also does not report a confidence interval for that difference.
- Rechecking significance every day and stopping as soon as p < 0.05 increases the chance of a false positive. Set the sample size and test duration in advance, or use a valid sequential-testing method.
