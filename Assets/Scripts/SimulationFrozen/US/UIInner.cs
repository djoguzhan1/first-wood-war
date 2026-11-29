using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
[AddComponentMenu("UI/UI Slider Container")]
public class UIInner : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024setStep_00241891 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal int _0024step_00241892;

			internal UIInner _0024self__00241893;

			public _0024(int step, UIInner self_)
			{
				_0024step_00241892 = step;
				_0024self__00241893 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241893.moving = true;
					_0024self__00241893.currentStep = _0024step_00241892;
					_0024self__00241893.checkStep();
					if (Application.isPlaying)
					{
						if (_0024self__00241893.writeKey != string.Empty)
						{
							PlayerPrefsExt.SetInt(_0024self__00241893.writeKey, _0024self__00241893.currentStep - 1);
						}
						if (_0024self__00241893.messageObject != null)
						{
							_0024self__00241893.messageObject.SendMessage("onEvent", _0024self__00241893.gameObject, SendMessageOptions.DontRequireReceiver);
						}
					}
					_0024self__00241893.BroadcastMessage("SetStep", _0024self__00241893.currentStep, SendMessageOptions.DontRequireReceiver);
					result = (Yield(2, new WaitForSeconds(0.5f)) ? 1 : 0);
					break;
				case 2:
					_0024self__00241893.moving = false;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal int _0024step_00241894;

		internal UIInner _0024self__00241895;

		public _0024setStep_00241891(int step, UIInner self_)
		{
			_0024step_00241894 = step;
			_0024self__00241895 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024step_00241894, _0024self__00241895);
		}
	}

	private int currentStep;

	public int defaultStep;

	public float stepValue;

	public int steps;

	public string writeKey;

	public GameObject messageObject;

	private Vector2 startPos;

	private float value;

	private bool moving;

	private float delta;

	private float lastTimeMoving;

	public UIInner()
	{
		writeKey = string.Empty;
	}

	public virtual void AddInnerDrag(GameObject go)
	{
		int i = 0;
		Component[] components = go.GetComponents(typeof(UIInnerDrag));
		for (int length = components.Length; i < length; i++)
		{
			if ((bool)(UIInnerDrag)components[i])
			{
				UnityEngine.Object.DestroyImmediate((UIInnerDrag)components[i]);
			}
		}
		go.AddComponent(typeof(UIInnerDrag));
	}

	public virtual void OnShow()
	{
		if (enabled)
		{
			BroadcastMessage("OnStart", SendMessageOptions.DontRequireReceiver);
			StartCoroutine_Auto(setStep(defaultStep));
		}
	}

	public virtual void OnDragBegin(Vector2 fingerPos, Vector2 startPos)
	{
		if (!(Time.time <= lastTimeMoving + 2f))
		{
			moving = false;
		}
		if (!moving)
		{
			this.startPos = fingerPos;
		}
	}

	public virtual void OnDragMove(Vector2 fingerPos, Vector2 delta)
	{
		if (!moving)
		{
			value += (0f - delta.x) / 1000f;
			this.delta = delta.x;
			BroadcastMessage("SetMiddleValue", value, SendMessageOptions.DontRequireReceiver);
		}
	}

	public virtual void OnDragEnd(Vector2 fingerPos)
	{
		if (moving)
		{
			return;
		}
		if (!(Vector2.Distance(startPos, fingerPos) <= 100f))
		{
			if (!(delta >= 0f))
			{
				nextStep();
			}
			else if (!(delta <= 0f))
			{
				prevStep();
			}
		}
		else
		{
			StartCoroutine_Auto(setStep(currentStep));
		}
	}

	private void checkStep()
	{
		if (currentStep <= 0)
		{
			currentStep = steps;
		}
		if (currentStep > steps)
		{
			currentStep = 1;
		}
		float num = (float)steps - 1f;
		stepValue = (float)(currentStep - 1) / num;
		value = stepValue;
	}

	private IEnumerator setStep(int step)
	{
		return new _0024setStep_00241891(step, this).GetEnumerator();
	}

	public virtual void nextStepManual()
	{
		if (!moving)
		{
			currentStep++;
			StartCoroutine_Auto(setStep(currentStep));
		}
	}

	public virtual void prevStepManual()
	{
		if (!moving)
		{
			currentStep--;
			StartCoroutine_Auto(setStep(currentStep));
		}
	}

	private void nextStep()
	{
		currentStep++;
		StartCoroutine_Auto(setStep(currentStep));
	}

	private void prevStep()
	{
		currentStep--;
		StartCoroutine_Auto(setStep(currentStep));
	}

	public virtual void Main()
	{
	}
}
