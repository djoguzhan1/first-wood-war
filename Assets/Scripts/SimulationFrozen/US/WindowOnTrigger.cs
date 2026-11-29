using System;
using CompilerGenerated;

[Serializable]
public class WindowOnTrigger : MonoBehaviourExt
{
	public Windows.Type type;

	private Window win;

	public virtual void OnTrigger()
	{
		win = Windows.createWindow(type, new object[0]);
		win.lockBackground();
		win.setBackgroundActive();
		win.OnHided = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(win.destroy));
		win.show();
	}

	public virtual void OnTriggerSlider(UIMultiplayerSlider slider)
	{
		win = Windows.createWindow(type, new object[0]);
		win.unlockBackground();
		win.setBackgroundInactive();
		win.OnHide = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(slider.OnCloseWin));
		win.show();
	}

	public virtual void CloseWindow()
	{
		if (win != null)
		{
			win.hide();
		}
	}
}
