import argparse
from pathlib import Path

import evaluate
import numpy as np
from datasets import load_dataset
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    DataCollatorWithPadding,
    Trainer,
    TrainingArguments,
)


MODEL_NAME = "ProsusAI/finbert"
DATASET_NAME = "takala/financial_phrasebank"
DATASET_CONFIG = "sentences_allagree"
OUTPUT_DIR = Path("saved_models/finbert-finetuned")

LABEL_TO_ID = {
    "negative": 0,
    "neutral": 1,
    "positive": 2,
}

ID_TO_LABEL = {
    0: "negative",
    1: "neutral",
    2: "positive",
}


def prepare_labels(example):
    label = example["label"]

    if isinstance(label, str):
        example["label"] = LABEL_TO_ID[label.lower()]

    return example


def tokenize_dataset(dataset, tokenizer):
    def tokenize_function(example):
        return tokenizer(
            example["sentence"],
            truncation=True,
            padding=False,
            max_length=256,
        )

    return dataset.map(tokenize_function, batched=True)


def compute_metrics(eval_prediction):
    accuracy_metric = evaluate.load("accuracy")
    f1_metric = evaluate.load("f1")

    logits, labels = eval_prediction
    predictions = np.argmax(logits, axis=-1)

    accuracy = accuracy_metric.compute(
        predictions=predictions,
        references=labels,
    )

    f1 = f1_metric.compute(
        predictions=predictions,
        references=labels,
        average="weighted",
    )

    return {
        "accuracy": accuracy["accuracy"],
        "weighted_f1": f1["f1"],
    }


def fine_tune_model(epochs: int = 2, batch_size: int = 8):
    print("Loading financial sentiment dataset...")

    dataset = load_dataset(
        DATASET_NAME,
        DATASET_CONFIG,
        split="train",
    )

    dataset = dataset.map(prepare_labels)

    dataset = dataset.train_test_split(
        test_size=0.2,
        seed=42,
        stratify_by_column="label",
    )

    print("Loading tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

    print("Tokenising dataset...")
    tokenized_dataset = tokenize_dataset(dataset, tokenizer)

    print("Loading model...")
    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_NAME,
        num_labels=3,
        id2label=ID_TO_LABEL,
        label2id=LABEL_TO_ID,
    )

    data_collator = DataCollatorWithPadding(tokenizer=tokenizer)

    training_args = TrainingArguments(
        output_dir=str(OUTPUT_DIR),
        learning_rate=2e-5,
        per_device_train_batch_size=batch_size,
        per_device_eval_batch_size=batch_size,
        num_train_epochs=epochs,
        weight_decay=0.01,
        eval_strategy="epoch",
        save_strategy="epoch",
        logging_strategy="steps",
        logging_steps=25,
        load_best_model_at_end=True,
        metric_for_best_model="weighted_f1",
        greater_is_better=True,
        report_to="none",
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_dataset["train"],
        eval_dataset=tokenized_dataset["test"],
        tokenizer=tokenizer,
        data_collator=data_collator,
        compute_metrics=compute_metrics,
    )

    print("Starting fine-tuning...")
    trainer.train()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    trainer.save_model(str(OUTPUT_DIR))
    tokenizer.save_pretrained(str(OUTPUT_DIR))

    metrics = trainer.evaluate()

    print("Fine-tuning complete.")
    print(f"Model saved to: {OUTPUT_DIR}")
    print(metrics)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=2)
    parser.add_argument("--batch-size", type=int, default=8)

    args = parser.parse_args()

    fine_tune_model(
        epochs=args.epochs,
        batch_size=args.batch_size,
    )