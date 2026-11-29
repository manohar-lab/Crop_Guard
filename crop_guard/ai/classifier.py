"""Pre-classification interface for fast on-device or edge image filtering."""

from abc import ABC, abstractmethod


class Classifier(ABC):
    """Abstract interface for crop/disease pre-filter classifiers."""

    @abstractmethod
    def predict(self, image_bytes: bytes) -> tuple[str, float]:
        """Classify image and return (predicted_label, confidence_score).

        Returns:
            Tuple of (label, confidence between 0.0 and 1.0).
        """


class NoOpClassifier(Classifier):
    """Default no-op classifier used before a specialized CNN/ViT model is plugged in."""

    def predict(self, image_bytes: bytes) -> tuple[str, float]:
        """Return empty label and 0.0 confidence."""
        return ("", 0.0)
