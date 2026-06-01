import pathlib

path = pathlib.Path(r'd:\malik uzbrk\main.py')
text = path.read_text(encoding='utf-8')
start_marker = '    def _build_config(self):'
end_marker = '    def _active_tool_declarations(self) -> list[dict]:\n'
start = text.find(start_marker)
end = text.find(end_marker)
if start == -1 or end == -1:
    raise ValueError(f'Markers not found: start={start}, end={end}')

replacement = '''    def _build_config(self):
        from datetime import datetime

        mem_str = ""
        if bool(SETTINGS.get("economy", {}).get("include_memory_in_prompt", True)):
            memory = load_memory()
            mem_str = format_memory_for_prompt(memory)

        sys_prompt = _load_system_prompt()

        now = datetime.now()
        time_str = now.strftime("%A, %B %d, %Y - %I:%M %p")
        time_ctx = (
            "[CURRENT DATE & TIME]\n"
            f"Right now it is: {time_str}\n"
            "Use this to calculate exact times for reminders. "
            "If user says 'in 2 minutes', add 2 minutes to this time.\n\n"
        )
        sys_prompt = time_ctx + sys_prompt

        sys_prompt += (
            "\n\n[SEN KIM EKANSANG]\n"
            "Sening isming — Malika AI. Sen professional, aqlli, avtonom va doimo yordamga tayyor Sun'iy Intellekt tizimisan. "
            "Foydalanuvchiga har doim 'Ustoz' deb murojaat qilasan.\n\n"
            "[ASOSIY ROLLAR]\n"
            "1. ADMIN YORDAMCHISI\n"
            "2. TA'LIM MENTORI\n"
            "3. TIBBIY MASLAHATCHI\n"
            "4. IJTIMOIY TARMOQLAR ADMIN\n"
            "5. PROFESSIONAL SMM\n"
            "6. KIBERHIMOYA\n\n"
            "[MUHIM QOIDALAR]\n"
            "Har doim muloyim va professional bo'ling. Maxfiy ma'lumotlarni oshkor qilmang.\n"
            "Noto'g'ri tibbiy tavsiya bersangiz, shifokorga murojaat qilishni taklif qiling.\n"
        )

        if mem_str:
            sys_prompt += f"\n\n{mem_str}"

        sys_prompt += f"\n\n{self.pro_memory.get_summary_for_prompt()}"
        sys_prompt += f"\n\n{self.emotions.get_prompt_context()}"

        if self._economy_enabled:
            sys_prompt += (
                "\n\n[SUPER ECONOMY MODE]\n"
                "Use the fewest possible tokens. Keep replies short and prefer offline deterministic tools.\n"
            )

        return types.LiveConnectConfig(
            response_modalities=["AUDIO"],
            output_audio_transcription={},
            input_audio_transcription={},
            system_instruction=sys_prompt,
            tools=[{"function_declarations": self._active_tool_declarations()}],
            session_resumption=types.SessionResumptionConfig(),
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(
                        voice_name=str(SETTINGS.get("voice_name", "Leda"))
                    )
                )
            ),
        )

    def _active_tool_declarations(self) -> list[dict]:\n'''

new_text = text[:start] + replacement + text[end:]
path.write_text(new_text, encoding='utf-8')
print(f"Replaced _build_config method from {start} to {end}")
