import webview
from AppKit import NSAppearance, NSColor, NSEvent, NSNotificationCenter
from PyObjCTools import AppHelper

html_content = """
<body style="margin:0; background:#141C2B; color:white; font-family:sans-serif">
</body>
"""

window = webview.create_window(
    "SeaShell",
    html=html_content,
    width=800,
    height=500,
    resizable=False,
    background_color="#141C2B",
)


def style_window():
    def apply():
        mac_window = window.native
        color = NSColor.colorWithSRGBRed_green_blue_alpha_(20/255, 28/255, 43/255, 1)

        mac_window.setAppearance_(NSAppearance.appearanceNamed_("NSAppearanceNameDarkAqua"))
        mac_window.setStyleMask_(mac_window.styleMask() | (1 << 15))
        mac_window.setTitlebarAppearsTransparent_(True)
        mac_window.setTitlebarSeparatorStyle_(1)
        mac_window.setTitleVisibility_(1)

        bar = mac_window.standardWindowButton_(0).superview().superview()
        bar.setBackgroundColor_(NSColor.clearColor())

        mac_window.setOpaque_(False)
        mac_window.setBackgroundColor_(NSColor.clearColor())
        frame = mac_window.contentView().superview()
        frame.setWantsLayer_(True)
        frame.layer().setBackgroundColor_(color.CGColor())
        frame.layer().setCornerRadius_(24)
        frame.layer().setMasksToBounds_(True)
        mac_window.invalidateShadow()

        pressed = {"event": None}

        def drag_window(event):
            if event.window() != mac_window:
                return event
            if event.type() == 1:
                pressed["event"] = event
            elif pressed["event"] is not None:
                mac_window.performWindowDragWithEvent_(pressed["event"])
                pressed["event"] = None
                return None
            return event

        NSEvent.addLocalMonitorForEventsMatchingMask_handler_((1 << 1) | (1 << 6), drag_window)

        frame.layoutSubtreeIfNeeded()
        spots = []
        for number in (0, 1, 2):
            button = mac_window.standardWindowButton_(number)
            position = button.frame().origin
            spots.append((button, position.x + 16, position.y - 4))

        def place_buttons(notification=None):
            for button, x, y in spots:
                now = button.frame().origin
                if now.x != x or now.y != y:
                    button.setFrameOrigin_((x, y))

        place_buttons()
        NSNotificationCenter.defaultCenter().addObserverForName_object_queue_usingBlock_(
            "NSWindowDidUpdateNotification", mac_window, None, place_buttons
        )

    AppHelper.callAfter(apply)


window.events.shown += style_window
webview.start()