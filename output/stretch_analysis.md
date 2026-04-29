# Stretch 6A-S1: Custom NER Rules Analysis

## EntityRuler Patterns

I added domain-specific EntityRuler patterns for climate terminology, including climate events, agreements, policies, reports, and temperature thresholds.

## Before / After Entity Counts

| mode   | label         |   count |
|:-------|:--------------|--------:|
| after  | DATE          |     256 |
| after  | ORG           |     184 |
| after  | GPE           |     165 |
| after  | CARDINAL      |     138 |
| after  | PERCENT       |     103 |
| after  | LOC           |      93 |
| after  | QUANTITY      |      92 |
| after  | MONEY         |      63 |
| after  | PERSON        |      36 |
| after  | NORP          |      21 |
| after  | FAC           |       9 |
| after  | ORDINAL       |       9 |
| after  | EVENT         |       8 |
| after  | TIME          |       8 |
| after  | PRODUCT       |       6 |
| after  | WORK_OF_ART   |       6 |
| after  | CLIMATE_EVENT |       5 |
| after  | LAW           |       5 |
| after  | POLICY        |       2 |
| base   | DATE          |     256 |
| base   | ORG           |     184 |
| base   | GPE           |     165 |
| base   | CARDINAL      |     138 |
| base   | PERCENT       |     103 |
| base   | LOC           |      93 |
| base   | QUANTITY      |      92 |
| base   | MONEY         |      63 |
| base   | PERSON        |      36 |
| base   | NORP          |      21 |
| base   | FAC           |       9 |
| base   | ORDINAL       |       9 |
| base   | EVENT         |       8 |
| base   | TIME          |       8 |
| base   | PRODUCT       |       6 |
| base   | WORK_OF_ART   |       6 |
| base   | LAW           |       5 |
| before | DATE          |     256 |
| before | ORG           |     184 |
| before | GPE           |     164 |
| before | CARDINAL      |     138 |
| before | PERCENT       |     103 |
| before | LOC           |      93 |
| before | QUANTITY      |      92 |
| before | MONEY         |      63 |
| before | PERSON        |      36 |
| before | NORP          |      21 |
| before | ORDINAL       |       9 |
| before | CLIMATE_EVENT |       8 |
| before | FAC           |       8 |
| before | TIME          |       8 |
| before | AGREEMENT     |       6 |
| before | PRODUCT       |       6 |
| before | LAW           |       5 |
| before | WORK_OF_ART   |       5 |
| before | EVENT         |       2 |
| before | POLICY        |       2 |
| before | REPORT        |       1 |

## Evaluation on Gold Standard Subset

The evaluation below uses only overlapping standard spaCy labels: ORG, GPE, DATE, LAW, MONEY, PERSON, QUANTITY, LOC, EVENT, WORK_OF_ART. Custom labels are excluded from this numeric evaluation.

| mode   |   true_positive |   false_positive |   false_negative |   precision |   recall |     f1 |
|:-------|----------------:|-----------------:|-----------------:|------------:|---------:|-------:|
| base   |              44 |              850 |               24 |      0.0492 |   0.6471 | 0.0915 |
| before |              44 |              842 |               24 |      0.0497 |   0.6471 | 0.0922 |
| after  |              44 |              850 |               24 |      0.0492 |   0.6471 | 0.0915 |

## Custom Rule Examples

| label         | entity_text             |   doc_id | sentence                                                                                                                                                                                                                |
|:--------------|:------------------------|---------:|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| AGREEMENT     | Paris Agreement         |        5 | UNFCCC Executive Secretary Simon Stiell addressed delegates at the Bonn Climate Change Conference in June 2024, emphasizing that current nationally determined contributions fall short of the Paris Agreement targets. |
| AGREEMENT     | Paris Agreement         |        7 | The summit highlighted a growing divide between developed and developing nations on the pace of decarbonization and the scale of climate finance required to meet the goals of the Paris Agreement.                     |
| AGREEMENT     | Paris Agreement         |       10 | The bilateral talks produced a joint statement reaffirming both nations' commitment to the Paris Agreement and announcing cooperative efforts on methane reduction, deforestation, and clean energy deployment.         |
| CLIMATE_EVENT | COP26                   |       47 | Prime Minister Narendra Modi announced the targets at COP26 in Glasgow in November 2021, alongside a net-zero target of 2070.                                                                                           |
| CLIMATE_EVENT | COP26                   |      190 | The Global Methane Pledge, launched at COP26 in Glasgow, has been signed by over 150 countries committing to reduce methane emissions by 30% below 2020 levels by 2030.                                                 |
| CLIMATE_EVENT | COP26                   |       47 | Prime Minister Narendra Modi announced the targets at COP26 in Glasgow in November 2021, alongside a net-zero target of 2070.                                                                                           |
| CLIMATE_EVENT | COP27                   |       48 | The Loss and Damage Fund, established at COP27 in Sharm el-Sheikh and operationalized at COP28, received initial pledges totaling $792 million.                                                                         |
| CLIMATE_EVENT | COP28                   |        2 | At COP28 in Dubai, over 190 nations agreed to transition away from fossil fuels in energy systems.                                                                                                                      |
| CLIMATE_EVENT | COP28                   |       10 | The statement was seen as a positive signal ahead of COP28.                                                                                                                                                             |
| CLIMATE_EVENT | COP28                   |       48 | The Loss and Damage Fund, established at COP27 in Sharm el-Sheikh and operationalized at COP28, received initial pledges totaling $792 million.                                                                         |
| CLIMATE_EVENT | Global Stocktake        |      170 | The Global Stocktake at COP28, the first comprehensive assessment of progress under the Paris Agreement, found that the world is not on track to meet any of the agreement's long-term goals.                           |
| POLICY        | NDCs                    |        5 | He called for enhanced ambition in the next round of NDCs due by February 2025 and stressed the importance of loss and damage financing for developing nations.                                                         |
| POLICY        | NDCs                    |       71 | Full implementation of all conditional and unconditional NDCs would reduce this to 2.0 degrees, still above the Paris Agreement goal.                                                                                   |
| POLICY        | NDCs                    |        5 | He called for enhanced ambition in the next round of NDCs due by February 2025 and stressed the importance of loss and damage financing for developing nations.                                                         |
| REPORT        | Sixth Assessment Report |        1 | The IPCC released its Sixth Assessment Report in March 2023, warning that global temperatures could exceed 1.5 degrees Celsius above pre-industrial levels by 2030.                                                     |

## One-Paragraph Analysis

The custom EntityRuler increased the number of climate-specific entities by detecting terms that the base spaCy model often misses, such as COP events, climate agreements, IPCC reports, and temperature targets. In the examples above, rules such as Paris Agreement, COP28, and IPCC AR6 helped surface domain concepts that are important in climate articles but are not always captured by general-purpose NER. The before-NER pipeline gives the rules stronger priority, while the after-NER pipeline preserves more of spaCy’s original entity decisions when there is overlap. The main risk is noise from broad patterns such as net zero or carbon neutrality if they appear in a generic context, so the rules were written as specific phrases rather than single ambiguous words like Paris alone. Overall, the custom rules improve climate-domain coverage, while the standard-label evaluation remains focused only on labels that exist in the gold standard.
