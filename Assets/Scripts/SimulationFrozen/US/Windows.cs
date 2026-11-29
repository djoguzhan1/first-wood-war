using System;
using System.Collections;
using System.Collections.Generic;
using Boo.Lang;
using Boo.Lang.Runtime;
using CompilerGenerated;
using UnityEngine;
using UnityScript.Lang;

[Serializable]
public class Windows : MonoBehaviourExt
{
	[Serializable]
	public enum ButtonStyle
	{
		Green,
		Red,
		Yellow
	}

	[Serializable]
	public enum Type
	{
		MessageBox,
		Shop,
		LevelsChooser,
		Settings,
		Win,
		Defeat,
		LevelAchievements,
		HeroSkills,
		HeroUpgrades,
		HeroFreeNuts,
		Language,
		Achievement,
		MessageBoxTimed,
		Tutorial,
		TutorialLevel2,
		HeroMap,
		Waiting,
		SavedGames,
		UpgradesUnit,
		UpgradesSpecialItem,
		MultiplayerMatching,
		WaitingCancel,
		ShopExp,
		HeroSales,
		EarnedNuts,
		UpgradesSpecialItems,
		HeroSalesUnit,
		MultiplayerScores,
		TutorialLevel3
	}

	[NonSerialized]
	private static System.Collections.Generic.List<Window> currentWindows;

	public static Window createWindow(Type type)
	{
		if (type == Type.Waiting || type == Type.WaitingCancel)
		{
			Debug.Log("create!");
		}
		return createWindow(type, new Hash[1]
		{
			new Hash
			{
				{ "name", "close" },
				{ "title", "Close" },
				{
					"style",
					ButtonStyle.Green
				},
				{
					"event",
					new __Windows_createWindow_0024callable0_002456_50__(OnEvent)
				}
			}
		}, null);
	}

	public static Window createWindow(Type type, ICallable onWindowEvent)
	{
		return createWindow(type, new object[0], onWindowEvent);
	}

	public static Window createWindow(Type type, UnityScript.Lang.Array buttonsEvents)
	{
		return createWindow(type, buttonsEvents, null);
	}

	public static Window createWindow(Type type, UnityScript.Lang.Array buttonsEvents, ICallable onWindowEvent)
	{
		GameObject gameObject = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/UI/Windows/" + type.ToString()) as GameObject)) as GameObject;
		gameObject.transform.parent = null;
		gameObject.transform.localScale = Vector3.one;
		int num = 0;
		Window window = ((Window)gameObject.GetComponent(typeof(Window))) as Window;
		currentWindows.Add(window);
		num = currentWindows.Count;
		window.index = num;
		IEnumerator enumerator = UnityRuntimeServices.GetEnumerator(buttonsEvents);
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is Hashtable))
			{
				obj = RuntimeServices.Coerce(obj, typeof(Hashtable));
			}
			Hashtable hashtable = (Hashtable)obj;
			object obj2 = hashtable["name"];
			if (!(obj2 is string))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(string));
			}
			string obj3 = (string)obj2;
			object obj4 = hashtable["title"];
			if (!(obj4 is string))
			{
				obj4 = RuntimeServices.Coerce(obj4, typeof(string));
			}
			string title = (string)obj4;
			object obj5 = hashtable["event"];
			if (!(obj5 is ICallable))
			{
				obj5 = RuntimeServices.Coerce(obj5, typeof(ICallable));
			}
			window.addButton(obj3, title, (ICallable)obj5, (ButtonStyle)hashtable["style"]);
			UnityRuntimeServices.Update(enumerator, hashtable);
		}
		window.OnEvent = onWindowEvent;
		window.init();
		gameObject = null;
		return window;
	}

	public static void OnEvent(Window win, string buttonName)
	{
		if (buttonName == "close")
		{
			win.hide();
		}
	}

	public static void hideWindows()
	{
		IEnumerator enumerator = UnityRuntimeServices.GetEnumerator(currentWindows);
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is Window))
			{
				obj = RuntimeServices.Coerce(obj, typeof(Window));
			}
			Window window = (Window)obj;
			window.hide();
			UnityRuntimeServices.Update(enumerator, window);
		}
	}

	public virtual void Awake()
	{
		currentWindows = new System.Collections.Generic.List<Window>();
	}
}
