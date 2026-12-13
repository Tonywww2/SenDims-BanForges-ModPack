if (Platform.isClientEnvironment() && Platform.isLoaded('confluence')) {
    let TitleScreen = Java.loadClass('net.minecraft.client.gui.screens.TitleScreen');
    let ScreenInitPost = Java.loadClass('net.minecraftforge.client.event.ScreenEvent$Init$Post');
    let Priority = Java.loadClass('net.minecraftforge.eventbus.api.EventPriority');

    // 汇流用普通优先级添加成就按钮。只移动原按钮，保留它的点击事件。
    NativeEvents.onEvent(Priority.LOWEST, false, ScreenInitPost, event => {
        let screen = event.getScreen();
        if (!(screen instanceof TitleScreen)) return;

        for (let widget of event.getListenersList()) {
            if (widget.getClass().getName() != 'org.confluence.mod.client.event.GameClientEvents$1') continue;

            // 远古天境首次绘制时才将语言按钮放到右上角。沿用 20 × 20 的图标和 4 像素间距。
            let gap = 4;
            widget.setX(screen.width - widget.getWidth() - gap);
            widget.setY(gap + 20 + gap);
            break;
        }
    });
}
