using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class UnitMetaball : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024open_00241709 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal UnitMetaball _0024self__00241710;

			public _0024(UnitMetaball self_)
			{
				_0024self__00241710 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241710.unitMain.canAttack = false;
					_0024self__00241710.unitMover.stop();
					_0024self__00241710.unitMain.playAnimation(_0024self__00241710.openAnimation, _0024self__00241710.unitMover.props.movingAnimationsSpeed);
					result = (Yield(2, new WaitForSeconds(1f)) ? 1 : 0);
					break;
				case 2:
					_0024self__00241710.unitMain.unit.movement.speedFrom = _0024self__00241710.openedMovingSpeed;
					_0024self__00241710.unitMain.unit.movement.speedTo = _0024self__00241710.openedMovingSpeed;
					if (_0024self__00241710.unitMover.navMesh != null)
					{
						_0024self__00241710.unitMover.navMesh.acceleration = _0024self__00241710.acceleration;
						_0024self__00241710.unitMover.navMesh.speed = _0024self__00241710.openedMovingSpeed;
					}
					_0024self__00241710.curAnim = _0024self__00241710.openedAnimation;
					_0024self__00241710.curSpeed = _0024self__00241710.openedAnimationSpeed;
					_0024self__00241710.unitMover.state = UnitMover.UnitMoverState.Idle;
					_0024self__00241710.currentState = UnitMover.UnitMoverState.WaitForGroup;
					_0024self__00241710.unitMain.canAttack = true;
					_0024self__00241710.unitMover.play();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal UnitMetaball _0024self__00241711;

		public _0024open_00241709(UnitMetaball self_)
		{
			_0024self__00241711 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00241711);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024close_00241712 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal UnitMetaball _0024self__00241713;

			public _0024(UnitMetaball self_)
			{
				_0024self__00241713 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241713.unitMain.canAttack = false;
					_0024self__00241713.unitMover.stop();
					_0024self__00241713.unitMain.playAnimation(_0024self__00241713.closeAnimation, _0024self__00241713.unitMover.props.movingAnimationsSpeed);
					result = (Yield(2, new WaitForSeconds(1f)) ? 1 : 0);
					break;
				case 2:
					_0024self__00241713.unitMain.unit.movement.speedFrom = _0024self__00241713.closedMovingSpeed;
					_0024self__00241713.unitMain.unit.movement.speedTo = _0024self__00241713.closedMovingSpeed;
					if (_0024self__00241713.unitMover.navMesh != null)
					{
						_0024self__00241713.unitMover.navMesh.acceleration = _0024self__00241713.acceleration;
						_0024self__00241713.unitMover.navMesh.speed = _0024self__00241713.closedMovingSpeed;
					}
					_0024self__00241713.curAnim = _0024self__00241713.closedAnimation;
					_0024self__00241713.curSpeed = _0024self__00241713.closedAnimationSpeed;
					_0024self__00241713.unitMover.state = UnitMover.UnitMoverState.Idle;
					_0024self__00241713.currentState = UnitMover.UnitMoverState.WaitForGroup;
					_0024self__00241713.unitMain.canAttack = false;
					_0024self__00241713.unitMover.play();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal UnitMetaball _0024self__00241714;

		public _0024close_00241712(UnitMetaball self_)
		{
			_0024self__00241714 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00241714);
		}
	}

	public UnitMain unitMain;

	public UnitMover unitMover;

	public float acceleration;

	public float openedAnimationSpeed;

	public float closedAnimationSpeed;

	public float openedMovingSpeed;

	public float closedMovingSpeed;

	public string closeAnimation;

	public string openAnimation;

	public string closedAnimation;

	public string openedAnimation;

	public LayerMask killLayer;

	public float killInRadiusOnClosed;

	public string[] attackAnimations;

	private string curAnim;

	private float curSpeed;

	private bool opened;

	private float openedTimeCurrent;

	private float openedTime;

	private UnitMover.UnitMoverState currentState;

	public UnitMetaball()
	{
		acceleration = 50f;
		curAnim = string.Empty;
		openedTime = 30f;
		currentState = UnitMover.UnitMoverState.WaitForGroup;
	}

	public virtual void Start()
	{
		openedTimeCurrent = Time.time;
		unitMain.metaball = this;
	}

	public virtual void OnDestroy()
	{
		Players.completeGame();
	}

	public virtual void Update()
	{
		if (unitMover.state == UnitMover.UnitMoverState.Moving)
		{
			if (currentState != UnitMover.UnitMoverState.Moving)
			{
				currentState = UnitMover.UnitMoverState.Moving;
				this.unitMain.resetAnimationGroup();
				this.unitMain.playAnimation(new string[1] { curAnim }, "moving", curSpeed);
			}
			if (!(Time.time <= openedTimeCurrent))
			{
				openedTimeCurrent = Time.time + openedTime;
				opened = !opened;
				if (opened)
				{
					StartCoroutine(open());
				}
				else
				{
					StartCoroutine(close());
				}
				return;
			}
			if (!opened)
			{
				Collider[] array = Physics.OverlapSphere(transform.position, killInRadiusOnClosed, killLayer);
				UnitMain unitMain = null;
				int i = 0;
				Collider[] array2 = array;
				for (int length = array2.Length; i < length; i++)
				{
					unitMain = ((UnitMain)array2[i].GetComponent(typeof(UnitMain))) as UnitMain;
					if ((!(unitMain != null) || !unitMain.unit.envNeutral) && unitMain != null && !unitMain.destroing)
					{
						unitMain.destroy(withBonus: false);
						break;
					}
				}
			}
		}
		if (unitMover.state == UnitMover.UnitMoverState.Attack && this.unitMain.canAttack && currentState != UnitMover.UnitMoverState.Attack)
		{
			currentState = UnitMover.UnitMoverState.Attack;
			this.unitMain.resetAnimationGroup();
			this.unitMain.playAnimation(attackAnimations, "attack", unitMover.props.attackAnimationsSpeed);
		}
	}

	private IEnumerator open()
	{
		return new _0024open_00241709(this).GetEnumerator();
	}

	private IEnumerator close()
	{
		return new _0024close_00241712(this).GetEnumerator();
	}
}
