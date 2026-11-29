using System;
using CompilerGenerated;
using MEService;

[Serializable]
public class HeroWindows : MonoBehaviourExt
{
	[Serializable]
	public enum Event
	{
		EveryDay,
		Always
	}

	public Windows.Type windowType;

	public Event @event;

	public PlayerResources giveResources;

	public bool lockBack;

	public Window window;

	private bool giveRes;

	public HeroWindows()
	{
		lockBack = true;
	}

	public virtual void Start()
	{
		window = Windows.createWindow(windowType, new FwwBooCallable(new __Windows_createWindow_0024callable0_002456_50__(onEvents)));
	}

	public virtual void setInactive()
	{
		if (!(window == null))
		{
			window.hideAll();
		}
	}

	public virtual bool setActive()
	{
		int result;
		if (window == null)
		{
			result = 0;
		}
		else
		{
			bool flag = false;
			switch (@event)
			{
			case Event.EveryDay:
				if (!userWasToday())
				{
					flag = true;
				}
				break;
			case Event.Always:
				flag = true;
				break;
			}
			if (!flag)
			{
				result = 0;
			}
			else if (PlayerPrefsExt.GetInt("Level3Completed", 0) == 0)
			{
				window.hideAll();
				result = 0;
			}
			else
			{
				if (lockBack)
				{
					window.lockBackground();
					window.setBackgroundInactive();
				}
				else
				{
					window.contentWillTween();
				}
				giveRes = true;
				window.OnHide = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(onHide));
				window.show();
				result = 1;
			}
		}
		return (byte)result != 0;
	}

	private void onHide()
	{
		if (giveRes)
		{
			PlayerInfo.resources.mining(giveResources);
			giveRes = false;
			if (giveResources.gold > 0)
			{
				Service.user.properties.addValue("ResourcesGold", giveResources.gold);
				Service.RegisterUser(_0024adaptor_0024__VillageMain_upgradeVillage_0024callable8_0024755_69___0024Action_00242.Adapt(MainLoader.updateUserResources));
			}
			if (windowType == Windows.Type.HeroFreeNuts)
			{
				Notifications.Initialize();
				Notifications.RegisterNotificationNuts();
			}
		}
	}

	private void onEvents(Window win, string buttonName)
	{
		if (!(window == null))
		{
			window.doContentTween();
		}
	}

	private bool userWasToday()
	{
		int result;
		if (PlayerPrefsExt.GetInt("LoadCounter", 0) <= 2)
		{
			result = 1;
		}
		else if (PlayerPrefsExt.GetInt("Level1Completed", 0) == 0)
		{
			result = 1;
		}
		else if (PlayerPrefsExt.GetInt("Level2Completed", 0) == 0)
		{
			result = 1;
		}
		else
		{
			string text = PlayerPrefsExt.GetString("System.date", string.Empty);
			if (text == string.Empty)
			{
				result = 1;
			}
			else if (PlayerPrefsExt.GetString("System.currentDate." + windowType.ToString(), string.Empty) == text)
			{
				result = 1;
			}
			else
			{
				PlayerPrefsExt.SetString("System.currentDate." + windowType.ToString(), text);
				result = 0;
			}
		}
		return (byte)result != 0;
	}
}
