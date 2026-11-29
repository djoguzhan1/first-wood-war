using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class NeutralTriggerSwitch : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024Start_00241436 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal NeutralTriggerSwitch _0024self__00241437;

			public _0024(NeutralTriggerSwitch self_)
			{
				_0024self__00241437 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241437.startPos = _0024self__00241437.transform.localPosition;
					_0024self__00241437.platformTweenObject.duration = _0024self__00241437.duration;
					result = (Yield(2, new WaitForSeconds(_0024self__00241437.startDelay)) ? 1 : 0);
					break;
				case 2:
					_0024self__00241437.platformTweenObject.Play(_0024self__00241437.forward);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal NeutralTriggerSwitch _0024self__00241438;

		public _0024Start_00241436(NeutralTriggerSwitch self_)
		{
			_0024self__00241438 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00241438);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_SwitchItem_00241439 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal NeutralTriggerSwitch _0024self__00241440;

			public _0024(NeutralTriggerSwitch self_)
			{
				_0024self__00241440 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241440.moving = false;
					if (_0024self__00241440.forwardOnly)
					{
						_0024self__00241440.transform.localPosition = _0024self__00241440.startPos;
						_0024self__00241440.forward = true;
					}
					_0024self__00241440.disableAll();
					if (_0024self__00241440.forward)
					{
						_0024self__00241440.enableSide1();
					}
					else
					{
						_0024self__00241440.enableSide2();
					}
					result = (Yield(2, new WaitForSeconds(_0024self__00241440.waitTime)) ? 1 : 0);
					break;
				case 2:
					_0024self__00241440.enableAll();
					_0024self__00241440.forward = !_0024self__00241440.forward;
					if (_0024self__00241440.forwardOnly)
					{
						_0024self__00241440.forward = true;
						_0024self__00241440.platformTweenObject.Reset();
					}
					_0024self__00241440.moving = true;
					_0024self__00241440.platformTweenObject.Play(_0024self__00241440.forward);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal NeutralTriggerSwitch _0024self__00241441;

		public _0024_SwitchItem_00241439(NeutralTriggerSwitch self_)
		{
			_0024self__00241441 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00241441);
		}
	}

	public Transform platform;

	public UITweener platformTweenObject;

	public float startDelay;

	public float duration;

	public float waitTime;

	public NeutralTriggerEvent[] side1;

	public NeutralTriggerEvent[] side2;

	public bool checkEveryFrame;

	public bool forwardOnly;

	private bool forward;

	private Vector3 startPos;

	private bool moving;

	public NeutralTriggerSwitch()
	{
		duration = 5f;
		waitTime = 2f;
	}

	public virtual IEnumerator Start()
	{
		return new _0024Start_00241436(this).GetEnumerator();
	}

	public virtual void Update()
	{
		if (!moving || !checkEveryFrame)
		{
			return;
		}
		NeutralTriggerEvent neutralTriggerEvent = null;
		IEnumerator enumerator = side1.GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is NeutralTriggerEvent))
			{
				obj = RuntimeServices.Coerce(obj, typeof(NeutralTriggerEvent));
			}
			neutralTriggerEvent = (NeutralTriggerEvent)obj;
			neutralTriggerEvent.Check();
		}
	}

	public virtual void SwitchItem()
	{
		StartCoroutine(_SwitchItem());
	}

	private IEnumerator _SwitchItem()
	{
		return new _0024_SwitchItem_00241439(this).GetEnumerator();
	}

	private void enableAll()
	{
		NeutralTriggerEvent neutralTriggerEvent = null;
		IEnumerator enumerator = side1.GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is NeutralTriggerEvent))
			{
				obj = RuntimeServices.Coerce(obj, typeof(NeutralTriggerEvent));
			}
			neutralTriggerEvent = (NeutralTriggerEvent)obj;
			neutralTriggerEvent.enabled = true;
		}
		IEnumerator enumerator2 = side2.GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is NeutralTriggerEvent))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(NeutralTriggerEvent));
			}
			neutralTriggerEvent = (NeutralTriggerEvent)obj2;
			neutralTriggerEvent.enabled = true;
		}
	}

	private void disableAll()
	{
		NeutralTriggerEvent neutralTriggerEvent = null;
		IEnumerator enumerator = side1.GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is NeutralTriggerEvent))
			{
				obj = RuntimeServices.Coerce(obj, typeof(NeutralTriggerEvent));
			}
			neutralTriggerEvent = (NeutralTriggerEvent)obj;
			neutralTriggerEvent.enabled = false;
		}
		IEnumerator enumerator2 = side2.GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is NeutralTriggerEvent))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(NeutralTriggerEvent));
			}
			neutralTriggerEvent = (NeutralTriggerEvent)obj2;
			neutralTriggerEvent.enabled = false;
		}
	}

	private void enableSide1()
	{
		NeutralTriggerEvent neutralTriggerEvent = null;
		IEnumerator enumerator = side1.GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is NeutralTriggerEvent))
			{
				obj = RuntimeServices.Coerce(obj, typeof(NeutralTriggerEvent));
			}
			neutralTriggerEvent = (NeutralTriggerEvent)obj;
			neutralTriggerEvent.enabled = true;
			if (neutralTriggerEvent.checkOnce && forward)
			{
				neutralTriggerEvent.OnEnable();
				neutralTriggerEvent.Check();
				neutralTriggerEvent.enabled = false;
			}
		}
	}

	private void enableSide2()
	{
		NeutralTriggerEvent neutralTriggerEvent = null;
		IEnumerator enumerator = side2.GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is NeutralTriggerEvent))
			{
				obj = RuntimeServices.Coerce(obj, typeof(NeutralTriggerEvent));
			}
			neutralTriggerEvent = (NeutralTriggerEvent)obj;
			neutralTriggerEvent.enabled = true;
		}
	}
}
