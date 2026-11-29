using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using CompilerGenerated;
using UnityEngine;

[Serializable]
public class WorkerTree : NS
{
	[Serializable]
	public enum State
	{
		New,
		Dead
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024dieRPC_00241736 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal float _0024timer_00241737;

			internal float _0024_0024973_00241738;

			internal Vector3 _0024_0024974_00241739;

			internal float _0024_0024975_00241740;

			internal Vector3 _0024_0024976_00241741;

			internal float _0024_0024977_00241742;

			internal Vector3 _0024_0024978_00241743;

			internal float _0024_0024979_00241744;

			internal Vector3 _0024_0024980_00241745;

			internal WorkerTree _0024self__00241746;

			public _0024(WorkerTree self_)
			{
				_0024self__00241746 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241746.state = State.Dead;
					_0024timer_00241737 = 0f;
					goto case 2;
				case 2:
					if (_0024timer_00241737 <= 1f)
					{
						_0024timer_00241737 += Time.deltaTime / _0024self__00241746.speed;
						float num7 = (_0024_0024973_00241738 = Mathf.Lerp(0f, 60f, _0024timer_00241737));
						Vector3 vector10 = (_0024_0024974_00241739 = _0024self__00241746.tr.localEulerAngles);
						float num8 = (_0024_0024974_00241739.x = _0024_0024973_00241738);
						Vector3 vector11 = (_0024self__00241746.tr.localEulerAngles = _0024_0024974_00241739);
						result = (YieldDefault(2) ? 1 : 0);
					}
					else
					{
						result = (Yield(3, new WaitForSeconds(1f)) ? 1 : 0);
					}
					break;
				case 3:
				{
					float num = (_0024_0024975_00241740 = _0024self__00241746.initY - 10f);
					Vector3 vector = (_0024_0024976_00241741 = _0024self__00241746.tr.localPosition);
					float num2 = (_0024_0024976_00241741.y = _0024_0024975_00241740);
					Vector3 vector2 = (_0024self__00241746.tr.localPosition = _0024_0024976_00241741);
					float num3 = (_0024_0024977_00241742 = 0f);
					Vector3 vector4 = (_0024_0024978_00241743 = _0024self__00241746.tr.localEulerAngles);
					float num4 = (_0024_0024978_00241743.x = _0024_0024977_00241742);
					Vector3 vector5 = (_0024self__00241746.tr.localEulerAngles = _0024_0024978_00241743);
					_0024timer_00241737 = 0f;
					goto case 4;
				}
				case 4:
					if (_0024timer_00241737 <= 1f)
					{
						_0024timer_00241737 += Time.deltaTime / _0024self__00241746.relifeSpeed;
						float num5 = (_0024_0024979_00241744 = Mathf.Lerp(_0024self__00241746.initY - 10f, _0024self__00241746.initY, _0024timer_00241737));
						Vector3 vector7 = (_0024_0024980_00241745 = _0024self__00241746.tr.localPosition);
						float num6 = (_0024_0024980_00241745.y = _0024_0024979_00241744);
						Vector3 vector8 = (_0024self__00241746.tr.localPosition = _0024_0024980_00241745);
						result = (YieldDefault(4) ? 1 : 0);
						break;
					}
					_0024self__00241746.lifes = _0024self__00241746.lifesMax;
					_0024self__00241746.state = State.New;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal WorkerTree _0024self__00241747;

		public _0024dieRPC_00241736(WorkerTree self_)
		{
			_0024self__00241747 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00241747);
		}
	}

	private Transform tr;

	private float speed;

	private float relifeSpeed;

	public State state;

	public float lifesMax;

	public float lifes;

	public VillageMain villageMain;

	public UnitMain unitMain;

	private float initY;

	private UnitMain initingUnitMain;

	private bool initing;

	public WorkerTree()
	{
		speed = 1f;
		relifeSpeed = 10f;
	}

	public virtual void Awake()
	{
		tr = transform;
		initY = tr.localPosition.y;
	}

	public virtual void resetWorker()
	{
		unitMain = null;
	}

	public virtual void init(UnitMain unitMain)
	{
		if (initingUnitMain == null)
		{
			initing = false;
		}
		if (!initing)
		{
			initing = true;
			initingUnitMain = unitMain;
			NSView.RPC(this as MonoBehaviour, new __WorkerTree_init_0024callable4_002453_61__(initRPC).Method, NSTargets.All, unitMain.NSView.getViewID());
		}
	}

	[RPC]
	public virtual void initRPC(NetworkSolutionViewID viewID)
	{
		NetworkSolutionView networkSolutionView = NetworkSolutionMain.Find(viewID) as NetworkSolutionView;
		if (networkSolutionView != null)
		{
			UnitMain unitMain = ((UnitMain)networkSolutionView.GetComponentInChildren(typeof(UnitMain))) as UnitMain;
			if (unitMain != null)
			{
				this.unitMain = unitMain;
				this.unitMain.unitMover.orders.moveToTree(tr);
				initingUnitMain = null;
				initing = false;
			}
		}
	}

	public virtual bool canCatch(UnitMain unitMain)
	{
		return state != State.Dead && (this.unitMain == null || ((this.unitMain == unitMain) ? true : false));
	}

	public virtual bool canHit(UnitMain unitMain)
	{
		return state != State.Dead && !(this.unitMain != unitMain);
	}

	public virtual float hit(float damage)
	{
		float result;
		if (!canHit(unitMain))
		{
			result = 0f;
		}
		else
		{
			float num = damage;
			lifes -= damage;
			if (!(lifes > 0f))
			{
				num += lifes;
				lifes = 0f;
				die();
				result = num;
			}
			else
			{
				result = num;
			}
		}
		return result;
	}

	private void die()
	{
		NSView.RPC(this as MonoBehaviour, new __WorkerTree_die_0024callable5_0024122_61__(dieRPC).Method, NSTargets.All);
	}

	[RPC]
	public virtual IEnumerator dieRPC()
	{
		return new _0024dieRPC_00241736(this).GetEnumerator();
	}
}
