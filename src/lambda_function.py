import json
import boto3
import os
from pydantic import ValidationError
# In a real deployment, you'd package pydantic in a Lambda Layer
# For the snippet, assume these classes are defined above or imported
# from models import MachineSensorData, DiagnosticOutput

# Initialize Clients
# Use 'bedrock-agent-runtime' for RAG and 'bedrock-runtime' for Nova
bedrock_agent = boto3.client('bedrock-agent-runtime')
bedrock_runtime = boto3.client('bedrock-runtime')

# Environment Variables
KB_ID = os.environ.get('KNOWLEDGE_BASE_ID') # Create this in Console manually for now
MODEL_ID = "amazon.nova-lite-v1:0" # Or Nova Micro for max savings

def lambda_handler(event, context):
    try:
        # 1. Parse & Validate Input (Pydantic)
        # Handle API Gateway event wrapper if present
        body = json.loads(event.get('body', '{}')) if 'body' in event else event
        sensor_data = MachineSensorData(**body)
        
        print(f"Analyzing sensor data for: {sensor_data.machine_id}")

        # 2. RAG: Retrieve Context from Manuals
        # We query the Knowledge Base to find what "high vibration" means for this machine
        rag_query = f"troubleshooting steps for {sensor_data.machine_id} high vibration {sensor_data.vibration_hz}Hz and temp {sensor_data.temperature_c}C"
        
        rag_response = bedrock_agent.retrieve(
            knowledgeBaseId=KB_ID,
            retrievalQuery={'text': rag_query},
            retrievalConfiguration={
                'vectorSearchConfiguration': {'numberOfResults': 3}
            }
        )
        
        # Extract text chunks from RAG response
        context_chunks = [result['content']['text'] for result in rag_response['retrievalResults']]
        context_text = "\n\n".join(context_chunks)

        # 3. Construct Prompt for Amazon Nova
        # Nova prompts work best with clear SYSTEM and USER separation
        system_prompt = """You are an expert Industrial Technician. 
        Analyze the sensor data and the provided technical manual context.
        Output ONLY valid JSON matching this schema:
        {
            "severity": "LOW|MEDIUM|HIGH|CRITICAL",
            "detected_anomaly": "Short description",
            "suggested_actions": ["Action 1", "Action 2"],
            "reference_manual_pages": ["Page X", "Section Y"],
            "confidence_score": 0.0-1.0,
            "technician_summary": "A brief, professional summary for the operator."
        }"""
        
        user_message = f"""
        SENSOR DATA:
        {sensor_data.model_dump_json()}
        
        TECHNICAL MANUAL CONTEXT:
        {context_text}
        
        Diagnose the issue.
        """

        # 4. Invoke Amazon Nova
        # Note: Nova uses the new Converse API structure (recommended)
        response = bedrock_runtime.converse(
            modelId=MODEL_ID,
            messages=[{
                "role": "user",
                "content": [{"text": user_message}]
            }],
            system=[{"text": system_prompt}],
            inferenceConfig={"temperature": 0.1} # Low temp for factual accuracy
        )
        
        # 5. Parse LLM Output
        llm_output_text = response['output']['message']['content'][0]['text']
        
        # Strip potential markdown code blocks ```json ... ```
        clean_json = llm_output_text.replace("```json", "").replace("```", "").strip()
        diagnosis_dict = json.loads(clean_json)
        
        # Add ID back for the UI
        diagnosis_dict['machine_id'] = sensor_data.machine_id
        
        # Validate output against our schema
        final_output = DiagnosticOutput(**diagnosis_dict)

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*' # For your UI
            },
            'body': final_output.model_dump_json()
        }

    except ValidationError as e:
        return {
            'statusCode': 400,
            'body': json.dumps({'error': 'Validation Error', 'details': e.errors()})
        }
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': 'Internal Server Error', 'details': str(e)})
        }