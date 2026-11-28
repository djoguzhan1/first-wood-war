using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class SkillWindow : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024showWindow_00241335 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal float _0024_0024883_00241336;

			internal Quaternion _0024_0024884_00241337;

			internal Vector3 _0024_0024885_00241338;

			internal float _0024_0024886_00241339;

			internal Quaternion _0024_0024887_00241340;

			internal Vector3 _0024_0024888_00241341;

			internal float _0024_0024889_00241342;

			internal Quaternion _0024_0024890_00241343;

			internal Vector3 _0024_0024891_00241344;

			internal float _0024_0024892_00241345;

			internal Quaternion _0024_0024893_00241346;

			internal Vector3 _0024_0024894_00241347;

			internal float _0024_0024895_00241348;

			internal Vector3 _0024_0024896_00241349;

			internal float _0024_0024897_00241350;

			internal Vector3 _0024_0024898_00241351;

			internal GameObject _0024castObject_00241352;

			internal SkillWindow _0024self__00241353;

			public _0024(GameObject castObject, SkillWindow self_)
			{
				_0024castObject_00241352 = castObject;
				_0024self__00241353 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241353.currentSkillItem = ((SkillItem)_0024castObject_00241352.GetComponent(typeof(SkillItem))) as SkillItem;
					if (!_0024self__00241353.currentSkillItem)
					{
						goto case 1;
					}
					if ((bool)_0024self__00241353.window)
					{
						_0024self__00241353.window.parent = _0024self__00241353.currentSkillItem.transform.parent;
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					goto IL_0421;
				case 2:
				{
					_0024self__00241353.window.localPosition = Vector3.zero;
					float num = (_0024_0024883_00241336 = 180f);
					Quaternion quaternion = (_0024_0024884_00241337 = _0024self__00241353.window.rotation);
					Vector3 vector = (_0024_0024885_00241338 = _0024_0024884_00241337.eulerAngles);
					float num2 = (_0024_0024885_00241338.y = _0024_0024883_00241336);
					Vector3 vector2 = (_0024_0024884_00241337.eulerAngles = _0024_0024885_00241338);
					Quaternion quaternion2 = (_0024self__00241353.window.rotation = _0024_0024884_00241337);
					_0024self__00241353.labelHeader.pivot = UIWidget.Pivot.TopRight;
					_0024self__00241353.labelText.pivot = UIWidget.Pivot.TopRight;
					_0024self__00241353.labelLevel.pivot = UIWidget.Pivot.TopLeft;
					float num3 = (_0024_0024886_00241339 = 180f);
					Quaternion quaternion4 = (_0024_0024887_00241340 = _0024self__00241353.labelHeader.transform.localRotation);
					Vector3 vector4 = (_0024_0024888_00241341 = _0024_0024887_00241340.eulerAngles);
					float num4 = (_0024_0024888_00241341.y = _0024_0024886_00241339);
					Vector3 vector5 = (_0024_0024887_00241340.eulerAngles = _0024_0024888_00241341);
					Quaternion quaternion5 = (_0024self__00241353.labelHeader.transform.localRotation = _0024_0024887_00241340);
					float num5 = (_0024_0024889_00241342 = 180f);
					Quaternion quaternion7 = (_0024_0024890_00241343 = _0024self__00241353.labelText.transform.localRotation);
					Vector3 vector7 = (_0024_0024891_00241344 = _0024_0024890_00241343.eulerAngles);
					float num6 = (_0024_0024891_00241344.y = _0024_0024889_00241342);
					Vector3 vector8 = (_0024_0024890_00241343.eulerAngles = _0024_0024891_00241344);
					Quaternion quaternion8 = (_0024self__00241353.labelText.transform.localRotation = _0024_0024890_00241343);
					float num7 = (_0024_0024892_00241345 = 180f);
					Quaternion quaternion10 = (_0024_0024893_00241346 = _0024self__00241353.labelLevel.transform.localRotation);
					Vector3 vector10 = (_0024_0024894_00241347 = _0024_0024893_00241346.eulerAngles);
					float num8 = (_0024_0024894_00241347.y = _0024_0024892_00241345);
					Vector3 vector11 = (_0024_0024893_00241346.eulerAngles = _0024_0024894_00241347);
					Quaternion quaternion11 = (_0024self__00241353.labelLevel.transform.localRotation = _0024_0024893_00241346);
					float num9 = (_0024_0024895_00241348 = 30f);
					Vector3 vector13 = (_0024_0024896_00241349 = _0024self__00241353.labelText.transform.localPosition);
					float num10 = (_0024_0024896_00241349.z = _0024_0024895_00241348);
					Vector3 vector14 = (_0024self__00241353.labelText.transform.localPosition = _0024_0024896_00241349);
					float num11 = (_0024_0024897_00241350 = 30f);
					Vector3 vector16 = (_0024_0024898_00241351 = _0024self__00241353.button.transform.localPosition);
					float num12 = (_0024_0024898_00241351.z = _0024_0024897_00241350);
					Vector3 vector17 = (_0024self__00241353.button.transform.localPosition = _0024_0024898_00241351);
					_0024self__00241353.window.gameObject.SetActive(value: true);
					goto IL_0421;
				}
				case 1:
					{
						result = 0;
						break;
					}
					IL_0421:
					_0024self__00241353.updateValues();
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal GameObject _0024castObject_00241354;

		internal SkillWindow _0024self__00241355;

		public _0024showWindow_00241335(GameObject castObject, SkillWindow self_)
		{
			_0024castObject_00241354 = castObject;
			_0024self__00241355 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024castObject_00241354, _0024self__00241355);
		}
	}

	public Transform window;

	private Transform back;

	private Transform button;

	private SkillItem currentSkillItem;

	private UILabel labelHeader;

	private UILabel labelText;

	private UILabel labelLevel;

	private string sourceLevelLabel;

	private int levelCurrent;

	private int levelMax;

	public virtual void Start()
	{
		if ((bool)window)
		{
			back = window.Find("Back");
			button = window.Find("Button");
			labelHeader = ((UILabel)window.Find("LabelHeader").GetComponent(typeof(UILabel))) as UILabel;
			labelText = ((UILabel)window.Find("LabelText").GetComponent(typeof(UILabel))) as UILabel;
			labelLevel = ((UILabel)window.Find("LabelLevel").GetComponent(typeof(UILabel))) as UILabel;
		}
		if ((bool)labelLevel)
		{
			sourceLevelLabel = labelLevel.text;
		}
	}

	public virtual void OnEnable()
	{
		hideWindow();
	}

	public virtual void OnDisable()
	{
		hideWindow();
	}

	public virtual IEnumerator showWindow(GameObject castObject)
	{
		return new _0024showWindow_00241335(castObject, this).GetEnumerator();
	}

	private void updateValues()
	{
		levelMax = currentSkillItem.maxSteps;
		levelCurrent = currentSkillItem.currentStep;
		if (Skills.getLevelPoints() == 0)
		{
			button.gameObject.SetActive(value: false);
		}
		else
		{
			button.gameObject.SetActive(value: true);
		}
		insertValues();
	}

	private void insertValues()
	{
		if ((bool)labelLevel)
		{
			string text = sourceLevelLabel;
			text = text.Replace("##", levelCurrent.ToString());
			text = text.Replace("$$", levelMax.ToString());
			labelLevel.text = text;
		}
	}

	public virtual void hideWindow()
	{
		if ((bool)window)
		{
			window.gameObject.SetActive(value: false);
		}
	}
}
