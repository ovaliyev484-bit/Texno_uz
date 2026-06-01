from google.genai import types
from google.genai._live_converters import _LiveConnectParameters_to_vertex, _LiveConnectParameters_to_mldev

class DummyApiClient:
    api_key = 'test'
    vertexai = False
    _http_options = type('o', (), {'api_version': 'v1'})
    _credentials = None
    project = None
    location = None
    custom_base_url = None

api_client = DummyApiClient()
config = types.LiveConnectConfig(
    response_modalities=['AUDIO'],
    system_instruction='test prompt',
    tools=[{'function_declarations': []}],
    session_resumption=types.SessionResumptionConfig(),
    speech_config=types.SpeechConfig(
        voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name='Leda')
        )
    ),
)
print('config model_dump:', config.model_dump(exclude_none=True))
param = types.LiveConnectParameters(model='test_model', config=config)
print('param model_dump:', param.model_dump(exclude_none=True))
print('mldev', _LiveConnectParameters_to_mldev(api_client, param.model_dump(exclude_none=True)))
print('vertex', _LiveConnectParameters_to_vertex(api_client, param.model_dump(exclude_none=True)))
