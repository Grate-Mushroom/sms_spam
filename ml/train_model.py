from pathlib import Path

from joblib import dump
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

PROJECT_FOLDER = Path(__file__).resolve().parents[1]
DATA_FILE = PROJECT_FOLDER / "data" / "SMSSpamCollection"


def read_messages(file_path: Path) -> tuple[list[str], list[str]]:
    """Читает SMS и убирает точные дубликаты."""
    labels_by_text: dict[str, set[str]] = {}

    for line in file_path.read_text(encoding="utf-8-sig").splitlines():
        parts = line.split("\t", maxsplit=1)
        if len(parts) != 2:
            continue

        label, text = parts
        if label in {"ham", "spam"}:
            labels_by_text.setdefault(text, set()).add(label)

    texts: list[str] = []
    labels: list[str] = []

    for text, text_labels in labels_by_text.items():
        if len(text_labels) == 1:
            texts.append(text)
            labels.append(next(iter(text_labels)))

    return texts, labels


def main() -> None:
    texts, labels = read_messages(DATA_FILE)
    print(f"Сообщений: {len(texts)}")

    x_train, x_test, y_train, y_test = train_test_split(
        texts,
        labels,
        test_size=0.2,
        random_state=42,
        stratify=labels,
    )

    model = Pipeline(
        [
            ("words", TfidfVectorizer()),
            ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced")),
        ]
    )

    model.fit(x_train, y_train)

    print(
        classification_report(
            y_test,
            model.predict(x_test),
            labels=["ham", "spam"],
            target_names=["Обычное SMS", "Спам"],
            zero_division=0,
        )
    )

    model_folder = PROJECT_FOLDER / "artifacts"
    model_folder.mkdir(exist_ok=True)
    dump(model, model_folder / "sms_model.joblib")
    print("Модель сохранена")


if __name__ == "__main__":
    main()
