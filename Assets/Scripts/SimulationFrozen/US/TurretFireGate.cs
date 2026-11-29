using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class TurretFireGate : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024close_00241491 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal TurretFireGate _0024self__00241492;

			public _0024(TurretFireGate self_)
			{
				_0024self__00241492 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241492.state == TurretGateState.Closed || _0024self__00241492.state == TurretGateState.Opening || _0024self__00241492.state == TurretGateState.Closing)
					{
						goto case 1;
					}
					_0024self__00241492.state = TurretGateState.Closing;
					result = (Yield(2, _0024self__00241492.StartCoroutine_Auto(_0024self__00241492.closeYield())) ? 1 : 0);
					break;
				case 2:
					_0024self__00241492.state = TurretGateState.Closed;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal TurretFireGate _0024self__00241493;

		public _0024close_00241491(TurretFireGate self_)
		{
			_0024self__00241493 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024self__00241493);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024open_00241494 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal TurretFireGate _0024self__00241495;

			public _0024(TurretFireGate self_)
			{
				_0024self__00241495 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241495.state == TurretGateState.Opened || _0024self__00241495.state == TurretGateState.Opening || _0024self__00241495.state == TurretGateState.Closing)
					{
						goto case 1;
					}
					_0024self__00241495.state = TurretGateState.Opening;
					result = (Yield(2, _0024self__00241495.StartCoroutine_Auto(_0024self__00241495.openYield())) ? 1 : 0);
					break;
				case 2:
					_0024self__00241495.state = TurretGateState.Opened;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal TurretFireGate _0024self__00241496;

		public _0024open_00241494(TurretFireGate self_)
		{
			_0024self__00241496 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024self__00241496);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024closeYield_00241497 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal float _0024timer_00241498;

			internal TurretFireGate _0024self__00241499;

			public _0024(TurretFireGate self_)
			{
				_0024self__00241499 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024timer_00241498 = 0f;
					goto case 2;
				case 2:
					if (_0024timer_00241498 < 1f)
					{
						_0024timer_00241498 += Time.deltaTime / _0024self__00241499.speed;
						_0024self__00241499.setVectors(_0024timer_00241498);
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

		internal TurretFireGate _0024self__00241500;

		public _0024closeYield_00241497(TurretFireGate self_)
		{
			_0024self__00241500 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00241500);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024openYield_00241501 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal float _0024timer_00241502;

			internal TurretFireGate _0024self__00241503;

			public _0024(TurretFireGate self_)
			{
				_0024self__00241503 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024timer_00241502 = 0f;
					goto case 2;
				case 2:
					if (_0024timer_00241502 < 1f)
					{
						_0024timer_00241502 += Time.deltaTime / _0024self__00241503.speed;
						_0024self__00241503.setVectors(_0024timer_00241502);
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

		internal TurretFireGate _0024self__00241504;

		public _0024openYield_00241501(TurretFireGate self_)
		{
			_0024self__00241504 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00241504);
		}
	}

	public TurretGateState state;

	public float speed;

	public Transform @object;

	public Vector3 openVector;

	private Vector3 objectClosedVector;

	private Vector3 objectOpenedVector;

	public TurretFireGate()
	{
		state = TurretGateState.Closed;
		speed = 0.5f;
	}

	public virtual void Start()
	{
		objectClosedVector = @object.localPosition;
		objectOpenedVector = objectClosedVector + openVector;
	}

	public virtual IEnumerator close()
	{
		return new _0024close_00241491(this).GetEnumerator();
	}

	public virtual IEnumerator open()
	{
		return new _0024open_00241494(this).GetEnumerator();
	}

	private IEnumerator closeYield()
	{
		return new _0024closeYield_00241497(this).GetEnumerator();
	}

	private IEnumerator openYield()
	{
		return new _0024openYield_00241501(this).GetEnumerator();
	}

	private void setVectors(float timer)
	{
		Vector3 vector = objectOpenedVector;
		Vector3 to = objectClosedVector;
		if (state == TurretGateState.Opening)
		{
			vector = objectClosedVector;
			to = objectOpenedVector;
		}
		@object.localPosition = Vector3.Lerp(vector, to, timer);
	}
}
