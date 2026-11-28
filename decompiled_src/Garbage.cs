using System;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class Garbage : MonoBehaviourExt
{
	public Texture[] clearReferences;

	public Texture[] clearOnMenu;

	public Texture[] clearOnGame;

	[NonSerialized]
	public static Garbage gc;

	public static void PreloadScene()
	{
		Application.LoadLevel("empty");
	}

	public static void Collect()
	{
		ObjectCache.Reset();
		GC.Collect();
		Resources.UnloadUnusedAssets();
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnLoadBegin += OnLoadBegin;
		GlobalEventsExt.OnLoadMenuAfterLast += OnLoadMenuAfterLast;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLoadBegin -= OnLoadBegin;
		GlobalEventsExt.OnLoadMenuAfterLast -= OnLoadMenuAfterLast;
	}

	public virtual void Start()
	{
		gc = this;
		for (int i = 0; i < clearReferences.Length; i++)
		{
			object obj = clearReferences[i] as object;
			if (!(obj is UnityEngine.Object))
			{
				obj = RuntimeServices.Coerce(obj, typeof(UnityEngine.Object));
			}
			Resources.UnloadAsset((UnityEngine.Object)obj);
		}
	}

	public virtual void OnLoadBegin()
	{
		for (int i = 0; i < clearOnGame.Length; i++)
		{
			object obj = clearOnGame[i] as object;
			if (!(obj is UnityEngine.Object))
			{
				obj = RuntimeServices.Coerce(obj, typeof(UnityEngine.Object));
			}
			Resources.UnloadAsset((UnityEngine.Object)obj);
		}
	}

	public virtual void OnLoadMenuAfterLast()
	{
		for (int i = 0; i < clearOnMenu.Length; i++)
		{
			object obj = clearOnMenu[i] as object;
			if (!(obj is UnityEngine.Object))
			{
				obj = RuntimeServices.Coerce(obj, typeof(UnityEngine.Object));
			}
			Resources.UnloadAsset((UnityEngine.Object)obj);
		}
	}
}
