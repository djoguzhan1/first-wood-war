using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class IgnoreTime : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024WaitForSecondsIgnore_00241218 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal float _0024startTime_00241219;

			internal float _0024endTime_00241220;

			internal float _0024time_00241221;

			public _0024(float time)
			{
				_0024time_00241221 = time;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024startTime_00241219 = Time.realtimeSinceStartup;
					_0024endTime_00241220 = Time.realtimeSinceStartup + _0024time_00241221;
					goto case 2;
				case 2:
					if (_0024startTime_00241219 < _0024endTime_00241220)
					{
						_0024startTime_00241219 = Time.realtimeSinceStartup;
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal float _0024time_00241222;

		public _0024WaitForSecondsIgnore_00241218(float time)
		{
			_0024time_00241222 = time;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024time_00241222);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024InvokeIgnore_00241223 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal ICallable _0024method_00241224;

			internal float _0024time_00241225;

			internal IgnoreTime _0024self__00241226;

			public _0024(ICallable method, float time, IgnoreTime self_)
			{
				_0024method_00241224 = method;
				_0024time_00241225 = time;
				_0024self__00241226 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, _0024self__00241226.StartCoroutine(_0024self__00241226.WaitForSecondsIgnore(_0024time_00241225))) ? 1 : 0);
					break;
				case 2:
					_0024method_00241224.Call(new object[0]);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal ICallable _0024method_00241227;

		internal float _0024time_00241228;

		internal IgnoreTime _0024self__00241229;

		public _0024InvokeIgnore_00241223(ICallable method, float time, IgnoreTime self_)
		{
			_0024method_00241227 = method;
			_0024time_00241228 = time;
			_0024self__00241229 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024method_00241227, _0024time_00241228, _0024self__00241229);
		}
	}

	private float startTime;

	private float lastTime;

	public override float realTimeDelta => Time.realtimeSinceStartup - startTime;

	public virtual void resetRealTimeDelta()
	{
		startTime = Time.realtimeSinceStartup;
	}

	public virtual IEnumerator WaitForSecondsIgnore(float time)
	{
		return new _0024WaitForSecondsIgnore_00241218(time).GetEnumerator();
	}

	public virtual IEnumerator InvokeIgnore(ICallable method, float time)
	{
		return new _0024InvokeIgnore_00241223(method, time, this).GetEnumerator();
	}
}
