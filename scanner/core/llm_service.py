from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from scanner.config import settings

class LLMService:
    def __init__(self):
        # Using Gemini-Pro
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=0,
            google_api_key=settings.GOOGLE_API_KEY,
            convert_system_message_to_human=True
        )

    def generate_module_info(self, module_name: str, context: str) -> dict:
        """
        Generates a short title and a description for a module based on file snippets.
        """
        prompt = ChatPromptTemplate.from_template(
            """
            Analysis Task:
            Module Name: '{module_name}'
            Code Context:
            {context}
            
            1. Provide a short, human-readable Title (max 5 words, Traditional Chinese).
            2. Provide a 1-sentence description (Traditional Chinese).
            
            Output JSON only:
            {{
                "title": "...",
                "description": "..."
            }}
            """
        )
        
        chain = prompt | self.llm
        try:
            response = chain.invoke({"module_name": module_name, "context": context})
            content = response.content.strip()
            # Cleanup markdown json
            import json
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            return json.loads(content)
        except Exception as e:
            print(f"Error generating info for {module_name}: {e}")
            return {"title": module_name, "description": "Analyzing..."}

    def generate_mermaid_flowchart(self, module_name: str, code_content: str) -> str:
        """
        Generates a Mermaid flowchart.
        """
        prompt = ChatPromptTemplate.from_template(
            """
            Role: System Architect.
            Task: Create a Mermaid.js diagram for module '{module_name}'.
            Code:
            {code_content}
            
            Rules:
            1. Output ONLY the raw mermaid code. No markdown code blocks.
            2. Use 'graph TD' or 'sequenceDiagram'.
            3. Labels in Traditional Chinese.
            """
        )
        
        chain = prompt | self.llm
        try:
            response = chain.invoke({"module_name": module_name, "code_content": code_content})
            clean_content = response.content.strip()
            clean_content = clean_content.replace("```mermaid", "").replace("```", "").strip()
            return clean_content
        except Exception as e:
            print(f"Error generating mermaid for {module_name}: {e}")
            return "graph TD;\nError[Generation Failed]"
