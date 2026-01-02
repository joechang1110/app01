"""
Service layer for LLM operations using OpenAI API.
Handles metadata transformation and natural language to SQL conversion.
"""

import json
from openai import OpenAI
from typing import Optional

from app.config import settings
from app.utils.errors import LLMServiceError


class LLMService:
    """Service for LLM operations using OpenAI API."""

    def __init__(self):
        """Initialize OpenAI client."""
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model
        self.temperature = settings.openai_temperature
        self.max_tokens = settings.openai_max_tokens

    def transform_metadata(self, raw_schema: dict) -> dict:
        """
        Transform raw PostgreSQL metadata into structured JSON format.

        Args:
            raw_schema: Raw metadata from information_schema

        Returns:
            Structured schema dict with tables, views, and columns

        Raises:
            LLMServiceError: If LLM transformation fails
        """
        try:
            # Create prompt for metadata transformation
            prompt = f"""
You are a database schema analyzer. Transform the following raw PostgreSQL metadata into a clean, structured JSON format.

Raw metadata:
{json.dumps(raw_schema, indent=2)}

Return a JSON object with this exact structure:
{{
  "tables": [
    {{
      "name": "table_name",
      "schema": "schema_name",
      "table_type": "table",
      "columns": [
        {{
          "name": "column_name",
          "data_type": "data_type",
          "is_nullable": true/false,
          "default_value": "default_value or null",
          "is_primary_key": true/false
        }}
      ],
      "row_count": 0
    }}
  ],
  "views": [
    // same structure as tables but with "table_type": "view"
  ],
  "total_tables": 0,
  "total_views": 0
}}

Instructions:
1. Separate tables and views based on table_type
2. Include all columns with their properties
3. Set is_primary_key to true only for primary key columns
4. Keep data types as returned from PostgreSQL
5. Return ONLY the JSON object, no markdown, no explanations
"""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a database metadata transformation expert. Return only valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=2000,  # Metadata can be large
                response_format={"type": "json_object"}
            )

            # Extract and parse response
            content = response.choices[0].message.content
            transformed_schema = json.loads(content)

            return transformed_schema

        except json.JSONDecodeError as e:
            raise LLMServiceError(f"Failed to parse LLM response as JSON: {e}")
        except Exception as e:
            raise LLMServiceError(f"Metadata transformation failed: {e}")

    def generate_sql_from_nl(
        self,
        nl_query: str,
        schema_context: Optional[dict] = None
    ) -> dict:
        """
        Generate SQL query from natural language input.

        Args:
            nl_query: Natural language query
            schema_context: Database schema context (tables, columns, etc.)

        Returns:
            Dict with 'sql', 'explanation', and 'confidence'

        Raises:
            LLMServiceError: If SQL generation fails
        """
        try:
            # Build schema context string
            schema_str = ""
            if schema_context:
                schema_str = "\n\nAvailable database schema:\n"

                # Add tables
                if schema_context.get("tables"):
                    schema_str += "\nTables:\n"
                    for table in schema_context["tables"][:20]:  # Limit to prevent token overflow
                        schema_str += f"- {table['schema']}.{table['name']}\n"
                        schema_str += "  Columns: "
                        column_info = [f"{col['name']} ({col['data_type']})" for col in table.get("columns", [])[:10]]
                        schema_str += ", ".join(column_info) + "\n"

                # Add views
                if schema_context.get("views"):
                    schema_str += "\nViews:\n"
                    for view in schema_context["views"][:10]:  # Limit views
                        schema_str += f"- {view['schema']}.{view['name']}\n"
                        schema_str += "  Columns: "
                        column_info = [f"{col['name']} ({col['data_type']})" for col in view.get("columns", [])[:10]]
                        schema_str += ", ".join(column_info) + "\n"

            # Create prompt for SQL generation
            prompt = f"""
You are an expert PostgreSQL query generator. Convert the following natural language query into a valid PostgreSQL SQL SELECT statement.

Natural language query: "{nl_query}"
{schema_str}

Requirements:
1. Generate ONLY SELECT statements (no INSERT, UPDATE, DELETE, DROP, ALTER, CREATE)
2. Use PostgreSQL-compatible syntax
3. Use proper table and column names from the schema
4. Include appropriate WHERE clauses, JOINs, and ORDER BY as needed
5. Do NOT add LIMIT clause (it will be added automatically)

Return a JSON object with this structure:
{{
  "sql": "SELECT ... FROM ... WHERE ...",
  "explanation": "Brief explanation of what the query does",
  "confidence": "high" or "medium" or "low"
}}

Return ONLY the JSON object, no markdown, no explanations outside the JSON.
"""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a PostgreSQL expert. Generate only SELECT queries. Return only valid JSON."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                response_format={"type": "json_object"}
            )

            # Extract and parse response
            content = response.choices[0].message.content
            result = json.loads(content)

            # Validate required fields
            if "sql" not in result:
                raise LLMServiceError("LLM response missing 'sql' field")

            # Ensure defaults
            result.setdefault("explanation", "")
            result.setdefault("confidence", "medium")

            return result

        except json.JSONDecodeError as e:
            raise LLMServiceError(f"Failed to parse LLM response as JSON: {e}")
        except Exception as e:
            raise LLMServiceError(f"SQL generation failed: {e}")


# Global LLM service instance
llm_service = LLMService()
