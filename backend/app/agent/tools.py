from typing import Optional, Dict, Any, List
from datetime import datetime
import json
from dateutil import parser
from pydantic import BaseModel, Field
from langchain_core.tools import tool

ALLOWED_FIELDS = ["hcp_name", "date", "product", "sentiment", "brochures_shared"]
ALLOWED_SENTIMENTS = ["positive", "neutral", "negative"]

class LogInteractionInput(BaseModel):
    hcp_name: Optional[str] = Field(None, description="Name of the Healthcare Professional")
    date: Optional[str] = Field(None, description="Date of the interaction (e.g., 'today', 'yesterday', '2023-10-25')")
    product: Optional[str] = Field(None, description="The product discussed")
    sentiment: Optional[str] = Field(None, description="The sentiment of the interaction (positive, neutral, negative)")
    brochures_shared: Optional[bool] = Field(None, description="Whether brochures were shared")

class EditInteractionInput(BaseModel):
    field_name: str = Field(..., description="The name of the field to edit (hcp_name, date, product, sentiment, brochures_shared)")
    new_value: Any = Field(..., description="The new value for the field")

def create_tools(form_state: Dict[str, Any]) -> List[Any]:
    """
    Creates and returns a list of LangChain tools that close over the provided form_state.
    This allows the tools to directly mutate the state dictionary.
    """

    @tool(args_schema=LogInteractionInput)
    def log_interaction(
        hcp_name: Optional[str] = None,
        date: Optional[str] = None,
        product: Optional[str] = None,
        sentiment: Optional[str] = None,
        brochures_shared: Optional[bool] = None
    ) -> str:
        """
        Extracts interaction details from natural language and updates the form state.
        Only updates fields that were confidently extracted.
        """
        updates = []
        if hcp_name is not None:
            form_state["hcp_name"] = hcp_name
            updates.append("hcp_name")
            
        if date is not None:
            # Resolve relative dates
            try:
                # basic fuzzy parsing, dateutil handles "today" / "yesterday" reasonably if configured, 
                # but we'll do a simple catch for common words to be safe
                lower_date = date.lower()
                if lower_date == "today":
                    parsed_date = datetime.now()
                elif lower_date == "yesterday":
                    parsed_date = datetime.now()
                else:
                    parsed_date = parser.parse(date, fuzzy=True)
                    
                if lower_date == "yesterday":
                     # python-dateutil parse doesn't natively do yesterday as datetime.now()-1day reliably without context
                     # so simple override
                     from datetime import timedelta
                     parsed_date = datetime.now() - timedelta(days=1)

                iso_date = parsed_date.date().isoformat()
                form_state["date"] = iso_date
                updates.append("date")
            except Exception:
                # Fallback if unparseable
                form_state["date"] = date
                updates.append("date")

        if product is not None:
            form_state["product"] = product
            updates.append("product")

        if sentiment is not None:
            norm_sentiment = sentiment.lower()
            if norm_sentiment in ALLOWED_SENTIMENTS:
                form_state["sentiment"] = norm_sentiment
                updates.append("sentiment")
            else:
                # map to neutral if invalid but extracted
                form_state["sentiment"] = "neutral"
                updates.append("sentiment")

        if brochures_shared is not None:
            form_state["brochures_shared"] = brochures_shared
            updates.append("brochures_shared")

        if updates:
            return f"Successfully updated fields: {', '.join(updates)}"
        return "No clear fields could be extracted to update."

    @tool(args_schema=EditInteractionInput)
    def edit_interaction(field_name: str, new_value: Any) -> str:
        """
        Updates a single specific field in the form state.
        """
        if field_name not in ALLOWED_FIELDS:
            return f"Error: '{field_name}' is not a valid field. Allowed fields are: {', '.join(ALLOWED_FIELDS)}"
        
        if field_name == "sentiment":
            val_str = str(new_value).lower()
            if val_str not in ALLOWED_SENTIMENTS:
                return f"Error: Invalid sentiment '{new_value}'. Must be one of {ALLOWED_SENTIMENTS}"
            form_state["sentiment"] = val_str
            
        elif field_name == "brochures_shared":
            if isinstance(new_value, str):
                new_value = new_value.lower() in ['true', '1', 't', 'y', 'yes']
            form_state["brochures_shared"] = bool(new_value)
            
        elif field_name == "date":
             try:
                 parsed_date = parser.parse(str(new_value), fuzzy=True)
                 form_state["date"] = parsed_date.date().isoformat()
             except Exception:
                 form_state["date"] = str(new_value)
        else:
            form_state[field_name] = str(new_value)
            
        return f"Successfully updated '{field_name}' to '{form_state[field_name]}'"

    @tool
    def reset_form() -> str:
        """
        Clears all fields in the form state back to their defaults.
        """
        form_state["hcp_name"] = ""
        form_state["date"] = ""
        form_state["product"] = ""
        form_state["sentiment"] = ""
        form_state["brochures_shared"] = False
        form_state["transcript"] = ""
        return "Form has been reset to defaults."

    @tool
    def validate_interaction() -> str:
        """
        Validates the current form state against business rules.
        Returns a JSON-formatted string of validation issues.
        """
        issues = []
        
        # HCP Name
        if not form_state.get("hcp_name"):
            issues.append({"field": "hcp_name", "status": "fail", "message": "HCP Name is required."})
        else:
            issues.append({"field": "hcp_name", "status": "pass", "message": "OK"})
            
        # Product
        if not form_state.get("product"):
            issues.append({"field": "product", "status": "fail", "message": "Product is required."})
        else:
            issues.append({"field": "product", "status": "pass", "message": "OK"})
            
        # Date
        date_str = form_state.get("date")
        if not date_str:
            issues.append({"field": "date", "status": "fail", "message": "Date is required."})
        else:
            try:
                parsed = parser.parse(date_str).date()
                if parsed > datetime.now().date():
                    issues.append({"field": "date", "status": "fail", "message": "Date cannot be in the future."})
                else:
                    issues.append({"field": "date", "status": "pass", "message": "OK"})
            except Exception:
                 issues.append({"field": "date", "status": "fail", "message": "Invalid date format."})

        # Sentiment
        if form_state.get("sentiment") not in ALLOWED_SENTIMENTS:
            issues.append({"field": "sentiment", "status": "fail", "message": f"Sentiment must be one of {ALLOWED_SENTIMENTS}"})
        else:
            issues.append({"field": "sentiment", "status": "pass", "message": "OK"})
            
        # Brochures Shared (Boolean, always passes validation as long as it exists, defaults to False)
        issues.append({"field": "brochures_shared", "status": "pass", "message": "OK"})
        
        return json.dumps(issues)

    @tool
    def summarize_interaction() -> str:
        """
        Generates a professional transcript paragraph from the current form state.
        Writes the result to the transcript field and returns it.
        """
        date = form_state.get("date") or "[Date]"
        hcp = form_state.get("hcp_name") or "[HCP Name]"
        product = form_state.get("product") or "[Product]"
        sentiment = form_state.get("sentiment") or "[sentiment]"
        brochures = "shared" if form_state.get("brochures_shared") else "not shared"
        
        transcript = (
            f"On {date}, the representative met with {hcp} to discuss {product}. "
            f"The overall sentiment of the interaction was {sentiment}. "
            f"Promotional brochures were {brochures}."
        )
        
        form_state["transcript"] = transcript
        return transcript

    return [log_interaction, edit_interaction, reset_form, validate_interaction, summarize_interaction]
