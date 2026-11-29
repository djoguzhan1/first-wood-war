using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
[AddComponentMenu("UI/UI Slider Inner")]
public class UISliderInner : UIInner
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024SetValue_00241930 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal float _0024newPosX_00241931;

			internal Vector3 _0024newPos_00241932;

			internal float _0024value_00241933;

			internal UISliderInner _0024self__00241934;

			public _0024(float value, UISliderInner self_)
			{
				_0024value_00241933 = value;
				_0024self__00241934 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024newPosX_00241931 = Mathf.Lerp(_0024self__00241934.startValue, _0024self__00241934.maxValue, _0024value_00241933);
					_0024newPos_00241932 = _0024self__00241934.objectSlider.localPosition;
					_0024newPos_00241932.x = _0024newPosX_00241931;
					if (_0024self__00241934.softMovings)
					{
						TweenPosition.Begin(_0024self__00241934.objectSlider.gameObject, 0.5f, _0024newPos_00241932);
						goto IL_00c8;
					}
					result = (Yield(2, new WaitForSeconds(0.5f)) ? 1 : 0);
					break;
				case 2:
					_0024self__00241934.objectSlider.localPosition = _0024newPos_00241932;
					goto IL_00c8;
				case 1:
					{
						result = 0;
						break;
					}
					IL_00c8:
					if (_0024self__00241934.sfx != null)
					{
						_0024self__00241934.sfx.Play(SFXEventBehaviour.SoundList.SoundFiles.MenuSwitchDifficulty);
					}
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal float _0024value_00241935;

		internal UISliderInner _0024self__00241936;

		public _0024SetValue_00241930(float value, UISliderInner self_)
		{
			_0024value_00241935 = value;
			_0024self__00241936 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024value_00241935, _0024self__00241936);
		}
	}

	public Transform objectSlider;

	public bool softMovings;

	public float startValue;

	public float maxValue;

	private Bounds bounds;

	private float pos01;

	public UISliderInner()
	{
		softMovings = true;
	}

	public virtual void SetMiddleValue(float value)
	{
		if (softMovings)
		{
			StartCoroutine_Auto(SetValue(value));
		}
	}

	public virtual IEnumerator SetValue(float value)
	{
		return new _0024SetValue_00241930(value, this).GetEnumerator();
	}

	public virtual void SetStep(int step)
	{
		StartCoroutine_Auto(SetValue(stepValue));
	}

	public virtual void OnStart()
	{
		if (!objectSlider)
		{
			objectSlider = transform;
		}
		bounds = NGUIMath.CalculateRelativeWidgetBounds(transform);
		bounds.size *= 2f;
		NGUITools.AddWidgetCollider(objectSlider.gameObject);
		AddInnerDrag(objectSlider.gameObject);
	}

	public override void Main()
	{
	}
}
