"""
NER service for extracting skills and entities from text.
"""
import sys
from pathlib import Path
from typing import List, Dict, Optional
import torch
from transformers import AutoTokenizer, AutoModel
from loguru import logger

# Add training module to path
training_path = Path(__file__).parent.parent.parent.parent / "training"
sys.path.insert(0, str(training_path))

from backend.config import settings
from backend.schemas.responses import Skill, Entity, ExtractedInfo

try:
    from models.bert_bilstm_crf import BertBiLstmCrf
except ImportError:
    logger.warning("Could not import BertBiLstmCrf from training module")
    BertBiLstmCrf = None


class NERService:
    """Service for Named Entity Recognition."""

    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize NER service.

        Args:
            model_path: Path to trained model checkpoint
        """
        self.model_path = model_path or settings.MODEL_PATH
        self.device = self._get_device()
        self.model = None
        self.tokenizer = None
        self.id2label = None
        self.label2id = None

        logger.info("NERService initializing...")

        # Try to load model
        try:
            self.load_model()
        except Exception as e:
            logger.warning(f"Could not load NER model: {e}")
            logger.info("NER service will work in fallback mode")

    def _get_device(self) -> torch.device:
        """Get available device."""
        if torch.cuda.is_available():
            return torch.device('cuda')
        elif torch.backends.mps.is_available():
            return torch.device('mps')
        else:
            return torch.device('cpu')

    def load_model(self):
        """Load trained NER model."""
        model_path = Path(self.model_path)

        if not model_path.exists():
            raise FileNotFoundError(f"Model not found at: {model_path}")

        logger.info(f"Loading NER model from: {model_path}")

        # Load checkpoint
        checkpoint = torch.load(model_path, map_location='cpu')

        self.id2label = checkpoint['id2label']
        self.label2id = checkpoint['label2id']
        model_name = checkpoint['model_name']
        config = checkpoint.get('config', {})

        logger.info(f"Model: {model_name}, Labels: {list(self.id2label.values())}")

        # Load tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        bert = AutoModel.from_pretrained(model_name)

        # Create model
        if BertBiLstmCrf is None:
            raise ImportError("BertBiLstmCrf not available")

        self.model = BertBiLstmCrf(
            bert=bert,
            num_labels=len(self.id2label),
            lstm_hidden=config.get('lstm_hidden', 256),
            lstm_layers=config.get('lstm_layers', 2),
            dropout=config.get('dropout', 0.3)
        )

        # Load weights
        self.model.load_state_dict(checkpoint['model_state'])
        self.model.to(self.device)
        self.model.eval()

        logger.info(f"Model loaded successfully on {self.device}")

    def extract_entities(self, text: str) -> ExtractedInfo:
        """
        Extract entities from text using NER model.

        Args:
            text: Input text

        Returns:
            ExtractedInfo with skills and other entities
        """
        if self.model is None:
            # Fallback: simple keyword extraction
            return self._fallback_extraction(text)

        try:
            # Tokenize
            tokens = text.split()

            if not tokens:
                return ExtractedInfo()

            # Encode
            encoding = self.tokenizer(
                tokens,
                is_split_into_words=True,
                return_tensors='pt',
                truncation=True,
                max_length=settings.MAX_LENGTH
            )

            input_ids = encoding['input_ids'].to(self.device)
            attention_mask = encoding['attention_mask'].to(self.device)

            # Predict
            with torch.no_grad():
                outputs = self.model(
                    input_ids=input_ids,
                    attention_mask=attention_mask
                )
                pred_ids = outputs['preds'][0]

            # Align predictions to tokens
            word_ids = encoding.word_ids(batch_index=0)
            predictions = []
            prev_word_id = None
            tag_idx = 0

            for word_id in word_ids:
                if word_id is None:
                    continue
                if word_id != prev_word_id:
                    tag = self.id2label[pred_ids[tag_idx]]
                    predictions.append((tokens[word_id], tag))
                    tag_idx += 1
                prev_word_id = word_id

            # Group entities
            return self._group_entities(predictions, text)

        except Exception as e:
            logger.error(f"Error in NER extraction: {e}")
            return self._fallback_extraction(text)

    def _group_entities(self, predictions: List[tuple], raw_text: str) -> ExtractedInfo:
        """
        Group BIO-tagged tokens into entities.

        Args:
            predictions: List of (token, tag) tuples
            raw_text: Original text

        Returns:
            ExtractedInfo object
        """
        skills = []
        experience = []
        education = []
        other_entities = []

        current_entity = []
        current_type = None

        for token, tag in predictions:
            if tag.startswith('B-'):
                # Save previous entity
                if current_entity and current_type:
                    entity_text = ' '.join(current_entity)
                    self._add_entity(
                        entity_text, current_type,
                        skills, experience, education, other_entities
                    )

                # Start new entity
                entity_type = tag[2:]  # Remove 'B-'
                current_entity = [token]
                current_type = entity_type

            elif tag.startswith('I-') and current_entity:
                # Continue entity
                current_entity.append(token)

            else:
                # Outside entity
                if current_entity and current_type:
                    entity_text = ' '.join(current_entity)
                    self._add_entity(
                        entity_text, current_type,
                        skills, experience, education, other_entities
                    )
                current_entity = []
                current_type = None

        # Don't forget last entity
        if current_entity and current_type:
            entity_text = ' '.join(current_entity)
            self._add_entity(
                entity_text, current_type,
                skills, experience, education, other_entities
            )

        return ExtractedInfo(
            skills=skills,
            experience=experience,
            education=education,
            other_entities=other_entities,
            raw_text=raw_text
        )

    def _add_entity(
        self,
        text: str,
        entity_type: str,
        skills: list,
        experience: list,
        education: list,
        other: list
    ):
        """Add entity to appropriate list."""
        if 'SKILL' in entity_type.upper():
            category = 'hard_skill' if 'HARD' in entity_type.upper() else 'soft_skill'
            skills.append(Skill(text=text, category=category, confidence=1.0))
        elif 'EXPERIENCE' in entity_type.upper():
            experience.append(Entity(text=text, type=entity_type, confidence=1.0))
        elif 'EDUCATION' in entity_type.upper():
            education.append(Entity(text=text, type=entity_type, confidence=1.0))
        else:
            other.append(Entity(text=text, type=entity_type, confidence=1.0))

    def _fallback_extraction(self, text: str) -> ExtractedInfo:
        """
        Fallback extraction using simple keyword matching.

        Args:
            text: Input text

        Returns:
            ExtractedInfo with basic extraction
        """
        logger.info("Using fallback extraction method")

        # Simple keyword-based extraction
        common_skills = [
            'python', 'java', 'javascript', 'react', 'node.js', 'sql',
            'machine learning', 'deep learning', 'aws', 'docker', 'kubernetes',
            'git', 'agile', 'scrum', 'communication', 'leadership'
        ]

        text_lower = text.lower()
        found_skills = []

        for skill in common_skills:
            if skill in text_lower:
                category = 'hard_skill' if skill in ['python', 'java', 'javascript'] else 'soft_skill'
                found_skills.append(Skill(
                    text=skill.title(),
                    category=category,
                    confidence=0.8
                ))

        return ExtractedInfo(
            skills=found_skills,
            raw_text=text
        )


# Global instance
ner_service = NERService()

