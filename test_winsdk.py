import asyncio

try:
    from winsdk.windows.ui.notifications.management import UserNotificationListener
    from winsdk.windows.ui.notifications import NotificationKinds, KnownNotificationBindings
except Exception as e:
    UserNotificationListener = None  # type: ignore
    NotificationKinds = None  # type: ignore
    KnownNotificationBindings = None  # type: ignore
    _WSDK_ERR = e

def on_notification_changed(listener, args):
    print("Notification changed event fired!")
    
async def main():
    if UserNotificationListener is None:
        print(f"[winsdk] Skipped: winsdk not installed ({_WSDK_ERR})")
        return
    listener = UserNotificationListener.current
    access = await listener.request_access_async()
    if access != 1:
        print("No access")
        return
        
    # listener.add_notification_changed(on_notification_changed)
    # Wait, winsdk event handlers are tricky.
    
    while True:
        notifs = await listener.get_notifications_async(NotificationKinds.TOAST)
        print(f"Current count: {len(notifs)}")
        for n in notifs:
            try:
                app = n.app_info.display_info.display_name
                binding = n.notification.visual.get_binding(KnownNotificationBindings.get_toast_generic())
                texts = [t.text for t in binding.get_text_elements()]
                print(f"[{app}] {texts}")
            except Exception as e:
                print("Error parsing", e)
        await asyncio.sleep(2)

if __name__ == "__main__":
    asyncio.run(main())
