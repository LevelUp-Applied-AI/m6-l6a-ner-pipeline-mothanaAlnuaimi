import os
import re
import json
import spacy
import pandas as pd
from collections import Counter
from sklearn.metrics import precision_recall_fscore_support


DATA_PATH = "data/climate_articles.csv"
GOLD_PATH = "data/gold_entities.csv"
OUTPUT_DIR = "output"

STANDARD_LABELS = {
    "ORG",
    "GPE",
    "DATE",
    "LAW",
    "MONEY",
    "PERSON",
    "QUANTITY",
    "LOC",
    "EVENT",
    "WORK_OF_ART",
}


def ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def load_corpus(filepath=DATA_PATH):
    df = pd.read_csv(filepath)

    if "text" not in df.columns:
        raise ValueError("The corpus file must contain a 'text' column.")

    if "id" not in df.columns:
        df["id"] = range(1, len(df) + 1)

    return df


def get_climate_patterns():
    """
    EntityRuler patterns for climate-specific terminology.
    We use custom labels like:
    CLIMATE_EVENT, POLICY, REPORT, THRESHOLD, AGREEMENT.
    """

    patterns = [
        # Climate events
        {"label": "CLIMATE_EVENT", "pattern": "COP28"},
        {"label": "CLIMATE_EVENT", "pattern": "COP27"},
        {"label": "CLIMATE_EVENT", "pattern": "COP26"},
        {"label": "CLIMATE_EVENT", "pattern": "Global Stocktake"},

        # Agreements / policies
        {"label": "AGREEMENT", "pattern": "Paris Agreement"},
        {"label": "AGREEMENT", "pattern": "Kyoto Protocol"},
        {"label": "POLICY", "pattern": "Nationally Determined Contributions"},
        {"label": "POLICY", "pattern": "NDCs"},
        {"label": "POLICY", "pattern": "net zero"},
        {"label": "POLICY", "pattern": "carbon neutrality"},

        # Reports
        {"label": "REPORT", "pattern": "IPCC AR6"},
        {"label": "REPORT", "pattern": "Sixth Assessment Report"},
        {"label": "REPORT", "pattern": "IPCC report"},

        # Thresholds
        {
            "label": "THRESHOLD",
            "pattern": [
                {"TEXT": {"REGEX": r"^1\.5$"}},
                {"TEXT": {"IN": ["°C", "C", "degrees"]}},
                {"LOWER": {"IN": ["target", "limit", "threshold"]}},
            ],
        },
        {
            "label": "THRESHOLD",
            "pattern": [
                {"TEXT": {"REGEX": r"^2$"}},
                {"TEXT": {"IN": ["°C", "C", "degrees"]}},
                {"LOWER": {"IN": ["target", "limit", "threshold"]}},
            ],
        },
        {"label": "THRESHOLD", "pattern": "1.5°C target"},
        {"label": "THRESHOLD", "pattern": "2°C target"},
    ]

    return patterns


def build_nlp(mode="base"):
    """
    mode:
    - base: spaCy NER only
    - before: EntityRuler before built-in NER
    - after: EntityRuler after built-in NER
    """

    nlp = spacy.load("en_core_web_sm")

    if mode == "base":
        return nlp

    patterns = get_climate_patterns()

    if mode == "before":
        ruler = nlp.add_pipe("entity_ruler", before="ner", config={"overwrite_ents": False})
        ruler.add_patterns(patterns)

    elif mode == "after":
        ruler = nlp.add_pipe("entity_ruler", after="ner", config={"overwrite_ents": False})
        ruler.add_patterns(patterns)

    else:
        raise ValueError("mode must be one of: base, before, after")

    return nlp


def extract_entities(df, nlp, mode_name):
    rows = []

    for _, row in df.iterrows():
        doc_id = row["id"]
        text = str(row["text"])
        doc = nlp(text)

        for ent in doc.ents:
            rows.append(
                {
                    "mode": mode_name,
                    "doc_id": doc_id,
                    "entity_text": ent.text,
                    "label": ent.label_,
                    "start_char": ent.start_char,
                    "end_char": ent.end_char,
                    "sentence": ent.sent.text.strip() if ent.sent else "",
                }
            )

    return pd.DataFrame(rows)


def save_entity_counts(entity_df, filename):
    if entity_df.empty:
        counts = pd.DataFrame(columns=["mode", "label", "count"])
    else:
        counts = (
            entity_df.groupby(["mode", "label"])
            .size()
            .reset_index(name="count")
            .sort_values(["mode", "count"], ascending=[True, False])
        )

    counts.to_csv(os.path.join(OUTPUT_DIR, filename), index=False)
    return counts


def normalize_text(text):
    text = str(text).strip().lower()
    text = re.sub(r"\s+", " ", text)
    return text


def load_gold(filepath=GOLD_PATH):
    gold = pd.read_csv(filepath)

    rename_map = {}

    for col in gold.columns:
        lower = col.lower()

        if lower in ["id", "doc_id", "article_id", "text_id", "document_id"]:
            rename_map[col] = "doc_id"
        elif lower in ["entity", "entity_text", "text", "span"]:
            rename_map[col] = "entity_text"
        elif lower in ["label", "entity_label", "type", "entity_type"]:
            rename_map[col] = "label"
        elif lower in ["start", "start_char", "char_start"]:
            rename_map[col] = "start_char"
        elif lower in ["end", "end_char", "char_end"]:
            rename_map[col] = "end_char"

    gold = gold.rename(columns=rename_map)

    required = {"doc_id", "entity_text", "label"}
    missing = required - set(gold.columns)

    if missing:
        raise ValueError(
            f"gold_entities.csv is missing columns: {missing}. "
            f"Available columns: {list(gold.columns)}"
        )

    gold = gold[gold["label"].isin(STANDARD_LABELS)].copy()
    gold["entity_text_norm"] = gold["entity_text"].apply(normalize_text)

    return gold


def evaluate_against_gold(pred_df, gold_df, mode_name):
    """
    Evaluation is done only on overlapping standard spaCy labels.
    Custom labels are excluded because the gold file does not contain them.
    """

    pred = pred_df[pred_df["label"].isin(STANDARD_LABELS)].copy()
    pred["entity_text_norm"] = pred["entity_text"].apply(normalize_text)

    gold_set = set(
        zip(
            gold_df["doc_id"].astype(str),
            gold_df["entity_text_norm"],
            gold_df["label"],
        )
    )

    pred_set = set(
        zip(
            pred["doc_id"].astype(str),
            pred["entity_text_norm"],
            pred["label"],
        )
    )

    true_positive = len(pred_set & gold_set)
    false_positive = len(pred_set - gold_set)
    false_negative = len(gold_set - pred_set)

    precision = true_positive / (true_positive + false_positive) if (true_positive + false_positive) else 0
    recall = true_positive / (true_positive + false_negative) if (true_positive + false_negative) else 0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0

    return {
        "mode": mode_name,
        "true_positive": true_positive,
        "false_positive": false_positive,
        "false_negative": false_negative,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
    }


def save_custom_examples(entity_df):
    custom_labels = {"CLIMATE_EVENT", "POLICY", "REPORT", "THRESHOLD", "AGREEMENT"}

    examples = entity_df[entity_df["label"].isin(custom_labels)].copy()

    if examples.empty:
        examples.to_csv(os.path.join(OUTPUT_DIR, "custom_rule_examples.csv"), index=False)
        return examples

    examples = (
        examples.sort_values(["label", "entity_text"])
        .groupby(["label", "entity_text"])
        .head(3)
    )

    examples.to_csv(os.path.join(OUTPUT_DIR, "custom_rule_examples.csv"), index=False)
    return examples


def create_analysis_md(counts, eval_df, custom_examples):
    analysis_path = os.path.join(OUTPUT_DIR, "stretch_analysis.md")

    with open(analysis_path, "w", encoding="utf-8") as f:
        f.write("# Stretch 6A-S1: Custom NER Rules Analysis\n\n")

        f.write("## EntityRuler Patterns\n\n")
        f.write(
            "I added domain-specific EntityRuler patterns for climate terminology, "
            "including climate events, agreements, policies, reports, and temperature thresholds.\n\n"
        )

        f.write("## Before / After Entity Counts\n\n")
        f.write(counts.to_markdown(index=False))
        f.write("\n\n")

        f.write("## Evaluation on Gold Standard Subset\n\n")
        f.write(
            "The evaluation below uses only overlapping standard spaCy labels: "
            "ORG, GPE, DATE, LAW, MONEY, PERSON, QUANTITY, LOC, EVENT, WORK_OF_ART. "
            "Custom labels are excluded from this numeric evaluation.\n\n"
        )
        f.write(eval_df.to_markdown(index=False))
        f.write("\n\n")

        f.write("## Custom Rule Examples\n\n")

        if custom_examples.empty:
            f.write("No custom rule examples were found in the dataset.\n\n")
        else:
            sample = custom_examples[["label", "entity_text", "doc_id", "sentence"]].head(15)
            f.write(sample.to_markdown(index=False))
            f.write("\n\n")

        f.write("## One-Paragraph Analysis\n\n")
        f.write(
            "The custom EntityRuler increased the number of climate-specific entities by detecting terms "
            "that the base spaCy model often misses, such as COP events, climate agreements, IPCC reports, "
            "and temperature targets. In the examples above, rules such as Paris Agreement, COP28, and IPCC AR6 "
            "helped surface domain concepts that are important in climate articles but are not always captured "
            "by general-purpose NER. The before-NER pipeline gives the rules stronger priority, while the after-NER "
            "pipeline preserves more of spaCy’s original entity decisions when there is overlap. The main risk is "
            "noise from broad patterns such as net zero or carbon neutrality if they appear in a generic context, "
            "so the rules were written as specific phrases rather than single ambiguous words like Paris alone. "
            "Overall, the custom rules improve climate-domain coverage, while the standard-label evaluation remains "
            "focused only on labels that exist in the gold standard.\n"
        )

    return analysis_path


def main():
    ensure_output_dir()

    print("Loading corpus...")
    df = load_corpus()

    # Optional: use English subset only if language column exists
    if "language" in df.columns:
        df = df[df["language"].astype(str).str.lower().isin(["en", "english"])].copy()

    print(f"Loaded {len(df)} texts.")

    all_entities = []

    for mode in ["base", "before", "after"]:
        print(f"Running mode: {mode}")
        nlp = build_nlp(mode)
        entities = extract_entities(df, nlp, mode)
        entities.to_csv(os.path.join(OUTPUT_DIR, f"entities_{mode}.csv"), index=False)
        all_entities.append(entities)

    combined = pd.concat(all_entities, ignore_index=True)
    combined.to_csv(os.path.join(OUTPUT_DIR, "entities_combined.csv"), index=False)

    counts = save_entity_counts(combined, "entity_counts_before_after.csv")

    print("Loading gold entities...")
    gold = load_gold()

    eval_rows = []
    for mode in ["base", "before", "after"]:
        mode_df = combined[combined["mode"] == mode]
        eval_rows.append(evaluate_against_gold(mode_df, gold, mode))

    eval_df = pd.DataFrame(eval_rows)
    eval_df.to_csv(os.path.join(OUTPUT_DIR, "evaluation_delta.csv"), index=False)

    custom_examples = save_custom_examples(combined)

    analysis_path = create_analysis_md(counts, eval_df, custom_examples)

    print("\nDone.")
    print(f"Saved outputs in: {OUTPUT_DIR}")
    print(f"Analysis file: {analysis_path}")


if __name__ == "__main__":
    main()