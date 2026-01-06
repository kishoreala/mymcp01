"""
Bedrock Knowledge Base RAG tools
"""
import logging
import boto3
import json
from typing import Dict
from fastmcp import Context
from pydantic import Field
from mcp.types import ToolAnnotations

logger = logging.getLogger(__name__)

async def ask_with_kb_impl(question: str) -> Dict:
    """
    RAG pipeline using Bedrock Knowledge Base (SEMANTIC SEARCH)
    
    Args:
        question: User's question
        
    Returns:
        Dict with answer, sources, and confidence
    """
    logger.info(f"🤔 Question asked: {question}")
    
    try:
        # Step 1: Search Bedrock Knowledge Base
        bedrock_agent = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
        
        kb_response = bedrock_agent.retrieve(
            knowledgeBaseId='VLXCOJTATR',
            retrievalQuery={'text': question},
            retrievalConfiguration={
                'vectorSearchConfiguration': {
                    'numberOfResults': 5
                }
            }
        )
        
        # Step 2: Extract results
        results = []
        for item in kb_response.get('retrievalResults', []):
            content = item.get('content', {}).get('text', '')
            location = item.get('location', {})
            s3_location = location.get('s3Location', {})
            source_file = s3_location.get('uri', '').split('/')[-1] if s3_location else 'Unknown'
            
            results.append({
                'content': content,
                'file': source_file,
                'score': item.get('score', 0)
            })
        
        if not results:
            return {
                "question": question,
                "answer": "I couldn't find relevant documentation. Try rephrasing your question.",
                "sources": [],
                "confidence": "low"
            }
        
        # Step 3: Build context for LLM
        context_parts = []
        sources = []
        
        for idx, result in enumerate(results[:3], 1):
            context_parts.append(
                f"[Source {idx}: {result['file']}]\n{result['content']}"
            )
            sources.append({
                "number": idx,
                "file": result['file'],
                "relevance_score": result['score']
            })
        
        context = "\n\n".join(context_parts)
        
        # Step 4: Call Claude (or replace with Travelers LLM later)
        system_prompt = """You are a helpful DevOps assistant. Answer questions based on the provided documentation. 
Be concise and accurate. Always cite which source(s) you used by mentioning [Source X]."""
        
        user_prompt = f"""Question: {question}

Documentation:
{context}

Please provide a clear, accurate answer based on the documentation above. Cite your sources using [Source X] notation."""
        
        bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
            "max_tokens": 1000,
            "temperature": 0.3
        }
        
        logger.info("📤 Sending to Claude via Bedrock...")
        response = bedrock.invoke_model(
            modelId="anthropic.claude-3-5-sonnet-20240620-v1:0",
            contentType="application/json",
            accept="application/json",
            body=json.dumps(body)
        )
        
        result = json.loads(response["body"].read())
        answer = result["content"][0]["text"]
        
        logger.info("✅ Received answer from Claude")
        
        return {
            "question": question,
            "answer": answer,
            "sources": sources,
            "confidence": "high" if len(sources) >= 2 else "medium"
        }
        
    except Exception as e:
        logger.error(f"❌ Error: {e}", exc_info=True)
        return {
            "question": question,
            "answer": f"Sorry, I encountered an error: {str(e)}",
            "sources": [],
            "confidence": "error"
        }


def register_rag_mcp_tool(mcp_server):
    """
    Register RAG as an MCP tool (so MCP clients can call it)
    """
    
    @mcp_server.tool(
        name="ask-devops-question",
        description="Ask questions about DevOps documentation using semantic search. Returns AI-generated answers with source citations.",
        annotations=ToolAnnotations(
            title="Ask DevOps Question",
            readOnlyHint=True,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=False,
        ),
        enabled=True,
    )
    async def ask_devops_question(
        ctx: Context,
        question: str = Field(description="Your question about DevOps, deployment, APIs, monitoring, etc.")
    ) -> dict:
        """
        Query the RAG system for DevOps documentation.
        
        Args:
            ctx: MCP request context
            question: User's question
            
        Returns:
            dict: Answer with sources and confidence level
        """
        try:
            # Log to MCP client (optional)
            await ctx.log(level="info", message=f"Processing question: {question}")
            
            # Call core RAG function
            result = await ask_with_kb_impl(question)
            
            return result
            
        except Exception as e:
            logger.error(f"Error in MCP tool: {e}")
            return {
                "error": str(e),
                "question": question
            }
