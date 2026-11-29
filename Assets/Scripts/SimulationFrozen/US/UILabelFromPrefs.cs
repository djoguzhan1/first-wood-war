using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class UILabelFromPrefs : UIPrefs
{
	[Serializable]
	public enum ValuesType
	{
		Int,
		String,
		Time,
		DateTime
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024replaceYield_00241896 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal UILabelFromPrefs _0024self__00241897;

			public _0024(UILabelFromPrefs self_)
			{
				_0024self__00241897 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (YieldDefault(2) ? 1 : 0);
					break;
				case 2:
					_0024self__00241897.replace();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal UILabelFromPrefs _0024self__00241898;

		public _0024replaceYield_00241896(UILabelFromPrefs self_)
		{
			_0024self__00241898 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00241898);
		}
	}

	public string text;

	public string key;

	public string appendText;

	public string appendKey;

	public bool appendPercent;

	public bool minusAppendValue;

	public bool hideOnZero;

	public GameObject[] hideObject;

	public bool hideAppendOnZero;

	public UISlicedSprite progressSprite;

	public UISlicedSprite progressAppendSprite;

	public int progressMax;

	public string maxValueKey;

	public int maxValue;

	public bool updateMaxValueFromAppend;

	public ValuesType valuesType;

	private bool hided;

	private bool appendHided;

	private UILabel label;

	private string curValue;

	private string curAppendValue;

	private int value;

	private int appendValue;

	private UITable uiTableToRefresh;

	private UILabelFromPrefsBridge uiBridge;

	public bool updateAlways;

	public bool updateEveryFrame;

	private float timer1;

	private float timer2;

	private bool forceChange;

	private bool progressDo1;

	private bool progressDo2;

	private float progress1From;

	private float progress1To;

	private float progress2From;

	private float progress2To;

	private bool inited;

	public UILabelFromPrefs()
	{
		text = string.Empty;
		key = string.Empty;
		appendText = string.Empty;
		appendKey = string.Empty;
		maxValueKey = string.Empty;
		valuesType = ValuesType.Int;
	}

	private IEnumerator replaceYield()
	{
		return new _0024replaceYield_00241896(this).GetEnumerator();
	}

	private void replace()
	{
		if (uiBridge != null)
		{
			if (uiBridge.bridgePlace == UILabelFromPrefsBridge.BridgePlace.Append)
			{
				appendText = uiBridge.text as string;
				if (string.IsNullOrEmpty(appendText))
				{
					StartCoroutine_Auto(replaceYield());
					return;
				}
			}
			else
			{
				this.text = uiBridge.text as string;
				if (string.IsNullOrEmpty(this.text))
				{
					StartCoroutine_Auto(replaceYield());
					return;
				}
			}
		}
		string text = this.text as string;
		text = text.Replace("##", string.Empty + curValue);
		string text2 = appendText as string;
		text2 = text2.Replace("##", string.Empty + curAppendValue);
		if (appendHided)
		{
			text2 = string.Empty;
		}
		update(text + string.Empty + text2);
	}

	private void checkValue()
	{
		string text = null;
		if (valuesType == ValuesType.Int)
		{
			value = PlayerPrefsExt.GetIntSecure(key, 0);
			if (!string.IsNullOrEmpty(appendKey))
			{
				int num = 1;
				if (minusAppendValue)
				{
					num = -1;
				}
				if (appendPercent)
				{
					appendValue = value + num * Mathf.CeilToInt((float)PlayerPrefsExt.GetIntSecure(appendKey, 0) * ((float)value / 100f));
				}
				else
				{
					appendValue = value + num * PlayerPrefsExt.GetIntSecure(appendKey, 0);
				}
				if (appendValue == value)
				{
					if ((bool)progressAppendSprite)
					{
						progressAppendSprite.enabled = false;
					}
				}
				else if ((bool)progressAppendSprite)
				{
					progressAppendSprite.enabled = true;
				}
			}
			if (updateMaxValueFromAppend)
			{
				maxValue = PlayerPrefsExt.GetIntSecure(appendKey, 0);
			}
			if (!string.IsNullOrEmpty(maxValueKey))
			{
				maxValue = PlayerPrefsExt.GetIntSecure(maxValueKey, 0);
			}
			if (maxValue > 0)
			{
				value %= maxValue;
				if (!string.IsNullOrEmpty(appendKey))
				{
					appendValue %= maxValue;
				}
			}
			text = value + string.Empty;
		}
		if (valuesType == ValuesType.String)
		{
			text = PlayerPrefsExt.GetString(key, string.Empty);
		}
		if (valuesType == ValuesType.Time)
		{
			text = Misc.formatTime(PlayerPrefsExt.GetFloat(key, 0f));
		}
		if (valuesType == ValuesType.DateTime)
		{
			text = Misc.formatDateTime(PlayerPrefsExt.GetFloat(key, 0f));
		}
		string text2 = string.Empty;
		if (!string.IsNullOrEmpty(appendKey))
		{
			text2 = PlayerPrefsExt.GetIntSecure(appendKey, 0) + string.Empty;
		}
		if (updateAlways || text != curValue || (!string.IsNullOrEmpty(appendKey) && text2 != curAppendValue))
		{
			forceChange = true;
			curValue = text;
			curAppendValue = text2;
			replace();
		}
	}

	private void update(string txt)
	{
		if ((bool)label)
		{
			label.text = txt;
			if (maxValue > 0 && (bool)progressSprite && (!progressDo1 || forceChange))
			{
				timer1 = 0f;
				progressDo1 = true;
				progress1From = progressSprite.transform.localScale.x;
				progress1To = value * progressMax / maxValue;
			}
			if (maxValue > 0 && (bool)progressAppendSprite && (!progressDo2 || forceChange))
			{
				timer2 = 0f;
				progressDo2 = true;
				progress2From = progressAppendSprite.transform.localScale.x;
				progress2To = appendValue * progressMax / maxValue;
			}
			if (forceChange)
			{
				forceChange = false;
			}
		}
	}

	private void smoothScale()
	{
		if (progressDo1 && (bool)progressSprite)
		{
			timer1 += 0.05f;
			float x = Mathf.Lerp(progress1From, progress1To, timer1);
			Vector3 localScale = progressSprite.transform.localScale;
			float num = (localScale.x = x);
			Vector3 vector = (progressSprite.transform.localScale = localScale);
			if (!(timer1 < 1f))
			{
				progressDo1 = false;
			}
		}
		if (progressDo2 && (bool)progressAppendSprite)
		{
			timer2 += 0.05f;
			float x2 = Mathf.Lerp(progress2From, progress2To, timer2);
			Vector3 localScale2 = progressAppendSprite.transform.localScale;
			float num2 = (localScale2.x = x2);
			Vector3 vector3 = (progressAppendSprite.transform.localScale = localScale2);
			if (!(timer1 < 1f))
			{
				progressDo2 = false;
			}
		}
	}

	public virtual void Start()
	{
		init();
		if (uiBridge == null)
		{
			OnPrefsUpdate();
		}
	}

	private void init()
	{
		if (!inited)
		{
			uiBridge = ((UILabelFromPrefsBridge)GetComponent(typeof(UILabelFromPrefsBridge))) as UILabelFromPrefsBridge;
			label = ((UILabel)GetComponent(typeof(UILabel))) as UILabel;
			if (hideObject.Length == 0)
			{
				hideObject = new GameObject[1];
				hideObject[0] = gameObject;
			}
			uiTableToRefresh = ((UITable)transform.parent.parent.GetComponent(typeof(UITable))) as UITable;
			inited = true;
		}
	}

	private bool isEmpty()
	{
		return (valuesType == ValuesType.Int) ? (PlayerPrefsExt.GetIntSecure(key, 0) == 0) : ((valuesType == ValuesType.String) ? (PlayerPrefsExt.GetString(key, string.Empty) == string.Empty) : ((valuesType != ValuesType.Time && valuesType != ValuesType.DateTime) || PlayerPrefsExt.GetFloat(key, 0f) == 0f));
	}

	private void hideShow()
	{
		GameObject gameObject = null;
		UIWidget uIWidget = null;
		StorageBoolean storageBoolean = null;
		if (isEmpty() && hideOnZero)
		{
			IEnumerator enumerator = hideObject.GetEnumerator();
			while (enumerator.MoveNext())
			{
				object obj = enumerator.Current;
				if (!(obj is GameObject))
				{
					obj = RuntimeServices.Coerce(obj, typeof(GameObject));
				}
				gameObject = (GameObject)obj;
				if (!(gameObject != null))
				{
					continue;
				}
				IEnumerator enumerator2 = gameObject.GetComponentsInChildren(typeof(UIWidget)).GetEnumerator();
				while (enumerator2.MoveNext())
				{
					object obj2 = enumerator2.Current;
					if (!(obj2 is UIWidget))
					{
						obj2 = RuntimeServices.Coerce(obj2, typeof(UIWidget));
					}
					uIWidget = (UIWidget)obj2;
					uIWidget.enabled = false;
				}
				storageBoolean = ((StorageBoolean)gameObject.GetComponent(typeof(StorageBoolean))) as StorageBoolean;
				if (storageBoolean != null)
				{
					storageBoolean.value = false;
				}
			}
			hided = true;
			if ((bool)uiTableToRefresh)
			{
				uiTableToRefresh.Reposition();
			}
		}
		else
		{
			IEnumerator enumerator3 = hideObject.GetEnumerator();
			while (enumerator3.MoveNext())
			{
				object obj3 = enumerator3.Current;
				if (!(obj3 is GameObject))
				{
					obj3 = RuntimeServices.Coerce(obj3, typeof(GameObject));
				}
				gameObject = (GameObject)obj3;
				if (!(gameObject != null))
				{
					continue;
				}
				IEnumerator enumerator4 = gameObject.GetComponentsInChildren(typeof(UIWidget)).GetEnumerator();
				while (enumerator4.MoveNext())
				{
					object obj4 = enumerator4.Current;
					if (!(obj4 is UIWidget))
					{
						obj4 = RuntimeServices.Coerce(obj4, typeof(UIWidget));
					}
					uIWidget = (UIWidget)obj4;
					uIWidget.enabled = true;
				}
				storageBoolean = ((StorageBoolean)gameObject.GetComponent(typeof(StorageBoolean))) as StorageBoolean;
				if (storageBoolean != null)
				{
					storageBoolean.value = true;
				}
			}
			hided = false;
		}
		if (string.IsNullOrEmpty(appendKey))
		{
			return;
		}
		if (PlayerPrefsExt.GetIntSecure(appendKey, 0) == 0 && hideAppendOnZero)
		{
			appendHided = true;
			if ((bool)uiTableToRefresh)
			{
				uiTableToRefresh.Reposition();
			}
		}
		else
		{
			appendHided = false;
		}
	}

	protected override void OnPrefsUpdate()
	{
		if ((enabled || updateAlways) && (gameObject.activeInHierarchy || updateAlways))
		{
			check();
		}
	}

	private void check()
	{
		init();
		hideShow();
		if (!hided)
		{
			checkValue();
		}
	}

	public override void UpdateHalf()
	{
		if (!hided)
		{
			smoothScale();
		}
		if (updateEveryFrame)
		{
			check();
		}
	}
}
