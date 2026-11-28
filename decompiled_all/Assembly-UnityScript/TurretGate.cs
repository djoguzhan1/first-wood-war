using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class TurretGate : MonoBehaviourExt
{
	[Serializable]
	public enum OpenType
	{
		Position,
		Rotation,
		Particle
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024onUnitsGone_00241505 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal TurretGate _0024self__00241506;

			public _0024(TurretGate self_)
			{
				_0024self__00241506 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241506.state == TurretGateState.Closed)
					{
						goto case 1;
					}
					_0024self__00241506.state = TurretGateState.Closing;
					result = (Yield(2, _0024self__00241506.StartCoroutine_Auto(_0024self__00241506.close())) ? 1 : 0);
					break;
				case 2:
					_0024self__00241506.state = TurretGateState.Closed;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal TurretGate _0024self__00241507;

		public _0024onUnitsGone_00241505(TurretGate self_)
		{
			_0024self__00241507 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024self__00241507);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024onUnitsStay_00241508 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal TurretGate _0024self__00241509;

			public _0024(TurretGate self_)
			{
				_0024self__00241509 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241509.state == TurretGateState.Opened)
					{
						goto case 1;
					}
					_0024self__00241509.state = TurretGateState.Opening;
					result = (Yield(2, _0024self__00241509.StartCoroutine_Auto(_0024self__00241509.open())) ? 1 : 0);
					break;
				case 2:
					_0024self__00241509.state = TurretGateState.Opened;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal TurretGate _0024self__00241510;

		public _0024onUnitsStay_00241508(TurretGate self_)
		{
			_0024self__00241510 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024self__00241510);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024open_00241511 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal float _0024timer_00241512;

			internal TurretGate _0024self__00241513;

			public _0024(TurretGate self_)
			{
				_0024self__00241513 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024timer_00241512 = 0f;
					if (_0024self__00241513.openType == OpenType.Particle)
					{
						_0024self__00241513.setVectors(_0024timer_00241512);
						goto IL_0096;
					}
					goto case 2;
				case 2:
					if (_0024timer_00241512 < 1f)
					{
						_0024timer_00241512 += Time.deltaTime / _0024self__00241513.speed;
						_0024self__00241513.setVectors(_0024timer_00241512);
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					goto IL_0096;
				case 1:
					{
						result = 0;
						break;
					}
					IL_0096:
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal TurretGate _0024self__00241514;

		public _0024open_00241511(TurretGate self_)
		{
			_0024self__00241514 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00241514);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024close_00241515 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal float _0024timer_00241516;

			internal TurretGate _0024self__00241517;

			public _0024(TurretGate self_)
			{
				_0024self__00241517 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024timer_00241516 = 0f;
					if (_0024self__00241517.openType == OpenType.Particle)
					{
						_0024self__00241517.setVectors(_0024timer_00241516);
						goto IL_0096;
					}
					goto case 2;
				case 2:
					if (_0024timer_00241516 < 1f)
					{
						_0024timer_00241516 += Time.deltaTime / _0024self__00241517.speed;
						_0024self__00241517.setVectors(_0024timer_00241516);
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					goto IL_0096;
				case 1:
					{
						result = 0;
						break;
					}
					IL_0096:
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal TurretGate _0024self__00241518;

		public _0024close_00241515(TurretGate self_)
		{
			_0024self__00241518 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00241518);
		}
	}

	public TurretGateState state;

	public BuildingMain buildingMain;

	public Transform[] objects;

	public Vector3[] objectsOpenVectors;

	private Vector3[] objectsOpenedVectors;

	private Vector3[] objectsClosedVectors;

	public OpenType openType;

	public float speed;

	public float colliderRadius;

	private LayerMask layerMask;

	private bool started;

	private float nextCheckTime;

	private float stepCheckTime;

	private float lastOpenedTime;

	public TurretGate()
	{
		state = TurretGateState.Closed;
		openType = OpenType.Position;
		speed = 0.5f;
		colliderRadius = 20f;
		stepCheckTime = 1f;
	}

	public virtual void start()
	{
		objectsOpenedVectors = new Vector3[objects.Length];
		objectsClosedVectors = new Vector3[objects.Length];
		layerMask = buildingMain.playerMain.getUnitsLayerList();
		int num = 0;
		int i = 0;
		Transform[] array = objects;
		for (int length = array.Length; i < length; i++)
		{
			if (openType == OpenType.Position)
			{
				ref Vector3 reference = ref objectsClosedVectors[num];
				reference = array[i].localPosition;
			}
			if (openType == OpenType.Rotation)
			{
				ref Vector3 reference2 = ref objectsClosedVectors[num];
				reference2 = array[i].localEulerAngles;
			}
			if (openType == OpenType.Position || openType == OpenType.Rotation)
			{
				ref Vector3 reference3 = ref objectsOpenedVectors[num];
				reference3 = objectsClosedVectors[num] + objectsOpenVectors[num];
			}
			num++;
		}
		started = true;
	}

	public virtual void Update()
	{
		if (started && !(Time.time <= nextCheckTime) && state != TurretGateState.Opening && state != TurretGateState.Closing)
		{
			nextCheckTime = Time.time + stepCheckTime;
			Collider[] array = Physics.OverlapSphere(transform.position, colliderRadius, layerMask);
			if (array != null && array.Length > 0)
			{
				StartCoroutine_Auto(onUnitsStay(array));
			}
			else
			{
				StartCoroutine_Auto(onUnitsGone());
			}
		}
	}

	public virtual IEnumerator onUnitsGone()
	{
		return new _0024onUnitsGone_00241505(this).GetEnumerator();
	}

	public virtual IEnumerator onUnitsStay(Collider[] colliders)
	{
		return new _0024onUnitsStay_00241508(this).GetEnumerator();
	}

	public virtual IEnumerator open()
	{
		return new _0024open_00241511(this).GetEnumerator();
	}

	public virtual IEnumerator close()
	{
		return new _0024close_00241515(this).GetEnumerator();
	}

	public virtual void setVectors(float timer)
	{
		int num = 0;
		int i = 0;
		Transform[] array = objects;
		for (int length = array.Length; i < length; i++)
		{
			if (openType == OpenType.Particle)
			{
				if (state == TurretGateState.Opening)
				{
					array[i].particleSystem.Stop();
				}
				else
				{
					array[i].particleSystem.Play();
				}
			}
			else
			{
				Vector3 vector = objectsOpenedVectors[num];
				Vector3 vector2 = objectsClosedVectors[num];
				Vector3 vector3 = vector;
				Vector3 to = vector2;
				if (state == TurretGateState.Opening)
				{
					vector3 = vector2;
					to = vector;
				}
				if (openType == OpenType.Position)
				{
					array[i].localPosition = Vector3.Lerp(vector3, to, timer);
				}
				if (openType == OpenType.Rotation)
				{
					array[i].localEulerAngles = Vector3.Lerp(vector3, to, timer);
				}
			}
			num++;
		}
	}
}
