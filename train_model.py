from pathlib import Path
from joblib import dump
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

PROJECT_FOLDER = Path(__file__).resolve().parent
DATA_FILE = PROJECT_FOLDER / "data" / "SMSSpamCollection"

def read_messages(file_path: Path) -> tuple[list[str], list[str]]:
    """Читает SMS и убирает точные дубликаты."""
    labels_by_text: dict[str, set[str]] = {}

    lines = file_path.read_text(encoding="utf-8-sig").splitlines()

    for line in lines:
        if not line.strip():
            continue

        parts = line.split("\t", maxsplit=1)
        if len(parts) != 2:
            continue

        label, text = parts

        if label not in {"ham", "spam"}:
            continue

        labels_by_text.setdefault(text, set()).add(label)

    texts: list[str] = []
    labels: list[str] = []

    for text, text_labels in labels_by_text.items():
        # Если одинаковый текст размечен по-разному, не используем его.
        if len(text_labels) != 1:
            continue

        texts.append(text)
        labels.append(next(iter(text_labels)))

    return texts, labels


def main() -> None:

    texts, labels = read_messages(DATA_FILE)
    print(f"Сообщений: {len(texts)}")

    text_train, text_test, labels_train, labels_test = train_test_split(
        texts,
        labels,
        test_size=0.2,
        random_state=42,
        stratify=labels,
    )

    model = Pipeline(
        steps=[
            ("words", TfidfVectorizer()),
            ("classifier", LogisticRegression(max_iter=1000)),
        ]
    )

    model.fit(text_train, labels_train)
    predictions = model.predict(text_test)

    print("\nРезультаты проверки модели:")
    print(
        classification_report(
            labels_test,
            predictions,
            labels=["ham", "spam"],
            target_names=["Обычное SMS", "Спам"],
            zero_division=0,
        )
    )

    model_folder = PROJECT_FOLDER / "artifacts"
    model_folder.mkdir(exist_ok=True)

    model_file = model_folder / "sms_model.joblib"
    dump(model, model_file)

if __name__ == "__main__":
    main()
