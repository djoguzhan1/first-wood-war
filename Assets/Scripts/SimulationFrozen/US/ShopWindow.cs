using System;
using CompilerGenerated;

[Serializable]
public class ShopWindow : MonoBehaviourExt
{
	[NonSerialized]
	private static Window window;

	public static void show()
	{
		if (window == null)
		{
			init();
		}
		window.lockBackground();
		window.setBackgroundInactive();
		window.OnHide = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(OnHide));
		window.OnShow = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(OnShow));
		window.show();
	}

	private static void init()
	{
		window = Windows.createWindow(Windows.Type.Shop, new object[0]);
	}

	private static void OnHide()
	{
		App.playGame();
	}

	private static void OnShow()
	{
		App.pauseGame(cameraStop: true, inMultiplayer: false);
	}
}
