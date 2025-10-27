import os
from livekit.agents import JobContext, WorkerOptions, cli
from livekit.agents.voice import Agent, AgentSession
from livekit.plugins.deepgram import STTv2, TTS
from livekit.plugins import openai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class VoiceAgent:
    def __init__(self):
        self.config = {
            'stt_model': 'flux-general-en',
            'stt_keyterms': [],
            'stt_eager_eot_threshold': 0.4,
            'tts_model': 'aura-2-andromeda-en',
            'llm_model': 'gpt-4o',
            'llm_temperature': 0.7,
            'llm_max_tokens': 1000
        }
        
    def update_config(self, new_config: dict):
        """Update agent configuration"""
        self.config.update(new_config)
        
    def create_agent(self) -> Agent:
        """Create a voice assistant agent with current configuration"""
        
        # STT Configuration with Deepgram
        stt = STTv2(
            model=self.config['stt_model'],
            keyterms=self.config['stt_keyterms'],
            eager_eot_threshold=self.config['stt_eager_eot_threshold'],
        )
        
        # TTS Configuration with Deepgram
        tts = TTS(
            model=self.config['tts_model'],
        )
        
        # LLM Configuration with OpenAI
        llm = openai.LLM(
            model=self.config['llm_model'],
            temperature=self.config['llm_temperature'],
            max_completion_tokens=self.config['llm_max_tokens'],
        )
        
        # Create agent with all components
        agent = Agent(
            instructions=self._get_agent_instructions(),
            stt=stt,
            tts=tts,
            llm=llm
        )
        
        return agent
    
    def _get_agent_instructions(self) -> str:
        """Get the system instructions for the voice assistant"""
        return """
        You are a helpful and conversational voice assistant. Your role is to assist users with their questions and requests.

        Key guidelines:
        - Be friendly, professional, and helpful
        - Answer questions clearly and concisely
        - Ask clarifying questions if you need more information
        - Provide accurate and helpful responses
        - Use a conversational, natural tone

        Always be polite and aim to provide the best assistance possible. If you don't have access to real-time information, acknowledge this and provide helpful alternatives or suggestions.
        """

# Global agent instance
voice_agent = VoiceAgent()

async def agent_entrypoint(ctx: JobContext):
    """Entry point for the voice agent"""
    print("Starting Voice Agent...")
    
    # Create the voice assistant
    agent = voice_agent.create_agent()
    
    # Create agent session and start it
    session = AgentSession()
    await session.start(agent)
    
    print("Voice agent started successfully!")

def main():
    """Main function to run the voice agent"""
    # Check for required environment variables
    required_vars = ['DEEPGRAM_API_KEY', 'OPENAI_API_KEY', 'LIVEKIT_URL', 'LIVEKIT_API_KEY', 'LIVEKIT_API_SECRET']
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"Error: Missing required environment variables: {', '.join(missing_vars)}")
        print("Please check your .env file and ensure all required variables are set.")
        print("Required variables:")
        for var in required_vars:
            print(f"  - {var}")
        return
    
    print("Starting LiveKit Voice Agent...")
    print("Make sure you have a LiveKit server running and a frontend connected.")
    
    # Create worker options
    worker_options = WorkerOptions(
        entrypoint_fnc=agent_entrypoint,
    )
    
    # Run the agent
    cli.run_app(worker_options)

if __name__ == '__main__':
    main()
