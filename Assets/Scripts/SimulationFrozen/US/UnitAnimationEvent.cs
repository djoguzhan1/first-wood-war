using System;

[Serializable]
public class UnitAnimationEvent : MonoBehaviourExt
{
	public UnitMover unitMover;

	public Trebuchet trebuchet;

	public virtual void reload1()
	{
		if ((bool)unitMover)
		{
			unitMover.reloadSlot = 1;
			unitMover.reload();
		}
	}

	public virtual void reload2()
	{
		if ((bool)unitMover)
		{
			unitMover.reloadSlot = 2;
			unitMover.reload();
		}
	}

	public virtual void reload()
	{
		if ((bool)unitMover)
		{
			unitMover.reloadSlot = 0;
			unitMover.reload();
		}
		if ((bool)trebuchet)
		{
			trebuchet.reload();
		}
	}

	public virtual void hit()
	{
		if ((bool)unitMover)
		{
			unitMover.hit();
		}
		if ((bool)trebuchet)
		{
			trebuchet.hit();
		}
		if (sfx != null)
		{
			sfx.OnClick();
		}
	}
}
