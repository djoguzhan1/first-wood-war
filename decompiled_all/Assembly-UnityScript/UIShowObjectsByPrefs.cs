using System;
using System.Collections;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class UIShowObjectsByPrefs : UIPrefs
{
	public string key;

	public int reqValue;

	public GameObject[] showObjects;

	public GameObject requireClickOn;

	public string requireClickOnTag;

	public string findTagPath;

	public bool makeObjectsChild;

	private bool clickSetup;

	public UIShowObjectsByPrefs()
	{
		key = string.Empty;
		requireClickOnTag = string.Empty;
		findTagPath = string.Empty;
	}

	public override void UpdateHalf()
	{
		OnPrefsUpdate();
	}

	protected override void OnPrefsUpdate()
	{
		if (string.IsNullOrEmpty(key))
		{
			return;
		}
		GameObject gameObject = null;
		if (!string.IsNullOrEmpty(requireClickOnTag))
		{
			requireClickOn = GameObject.FindWithTag(requireClickOnTag);
			if (requireClickOn != null)
			{
				requireClickOnTag = string.Empty;
			}
			if (makeObjectsChild && requireClickOn != null)
			{
				GameObject gameObject2 = requireClickOn;
				if (!string.IsNullOrEmpty(findTagPath))
				{
					Transform transform = gameObject2.transform.Find(findTagPath);
					if (transform != null)
					{
						MenuTutorialTrigger menuTutorialTrigger = ((MenuTutorialTrigger)gameObject2.GetComponent(typeof(MenuTutorialTrigger))) as MenuTutorialTrigger;
						if (menuTutorialTrigger != null)
						{
							MenuTutorialTrigger menuTutorialTrigger2 = (MenuTutorialTrigger)transform.gameObject.AddComponent(typeof(MenuTutorialTrigger));
							menuTutorialTrigger2.keys = menuTutorialTrigger.keys;
							menuTutorialTrigger2.values = menuTutorialTrigger.values;
							EventSendMessage eventSendMessage = ((EventSendMessage)transform.gameObject.GetComponent(typeof(EventSendMessage))) as EventSendMessage;
							if (eventSendMessage != null)
							{
								eventSendMessage.InitMenuTutorial();
							}
							UnityEngine.Object.Destroy(menuTutorialTrigger);
						}
						gameObject2 = transform.gameObject;
					}
				}
				IEnumerator enumerator = showObjects.GetEnumerator();
				while (enumerator.MoveNext())
				{
					object obj = enumerator.Current;
					if (!(obj is GameObject))
					{
						obj = RuntimeServices.Coerce(obj, typeof(GameObject));
					}
					gameObject = (GameObject)obj;
					if (gameObject != null)
					{
						Vector3 localPosition = gameObject.transform.localPosition;
						Quaternion localRotation = gameObject.transform.localRotation;
						gameObject.transform.parent = gameObject2.transform.parent;
						gameObject.transform.localPosition = localPosition;
						gameObject.transform.localRotation = localRotation;
					}
				}
				requireClickOn = gameObject2;
				clickSetup = false;
			}
		}
		IEnumerator enumerator2 = showObjects.GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is GameObject))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(GameObject));
			}
			gameObject = (GameObject)obj2;
			if (!(gameObject != null))
			{
				continue;
			}
			if (PlayerPrefsExt.GetInt(key, 0) == reqValue)
			{
				if (!gameObject.activeSelf)
				{
					gameObject.SetActive(value: true);
				}
				if (!(requireClickOn != null))
				{
					continue;
				}
				if (clickSetup)
				{
					if (UIButtonMessage.tutorialWaitForClickOn == null)
					{
						reqValue = 2;
					}
				}
				else
				{
					UIButtonMessage.tutorialWaitForClickOn = requireClickOn;
					clickSetup = true;
				}
			}
			else if (gameObject.activeSelf)
			{
				gameObject.SetActive(value: false);
			}
		}
	}
}
