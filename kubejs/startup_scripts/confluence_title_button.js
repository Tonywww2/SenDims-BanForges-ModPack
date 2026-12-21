// 右上角语言按钮的边距和高度。按钮定位由 SenDims 在 Screen.Init.Post 中完成。
if (Platform.isClientEnvironment() && Platform.isLoaded('confluence')) {
    let menu = Java.loadClass('com.tonywww.slashblade_sendims.client.confluence.ConfluenceClientAssets');
    menu.menuSpacing(4, 20);
}
