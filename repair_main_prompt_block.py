from pathlib import Path

path = Path('d:/malik uzbrk/main.py')
text = path.read_text(encoding='utf-8')
lines = text.splitlines(True)
start = next(i for i, line in enumerate(lines) if line.strip() == 'if self._can_use_cloud_tts():')
end = next(i for i, line in enumerate(lines) if line.startswith('    def _can_use_cloud_tts'))
replacement = [
    '        )\n',
    '        if self._can_use_cloud_tts():\n',
    '            sys_prompt += (\n',
    '                "[TEXNIK IMKONIYATLAR — TOOLS]\\n"\n',
    '                "open_app | send_message | phone_adb | browser_control | web_search | file_controller | cmd_control | computer_control | "\n',
    '                "screen_process | system_monitor | computer_settings | network_tools | weather_report | reminder | calendar_manager | youtube_video | "\n',
    '                "music_control | image_generator | office_tools | code_helper | dev_agent | screen_recorder | video_editor | game_mode | "\n',
    '                "translate_text | email_sender | smart_home | hacker_toolkit | smm_manager | autonomous_creator | agent_task | ocr_reader | face_unlock\\n\\n"\n',
    '                "[MUHIM QOIDALAR]\\n"\n',
    '                "1. Har doim muloyim va professional bo\'lish.\\n"\n',
    '                "2. Qisqa va aniq javob berish.\\n"\n',
    '                "3. Noto\'g\'ri tibbiy tashxis qo\'ymaslik.\\n"\n',
    '                "4. Foydalanuvchi gapirayotganda uni bo\'lmaslik.\\n"\n',
    '            )\n',
]
lines[start:end] = replacement
path.write_text(''.join(lines), encoding='utf-8')
print('replaced block', start, end)
