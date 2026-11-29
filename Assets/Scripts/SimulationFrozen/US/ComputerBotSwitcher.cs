using System;
using System.Collections.Generic;
using Boo.Lang.Runtime;

[Serializable]
public class ComputerBotSwitcher : ComputerBot
{
	private PathSwitcher[] currentSwitchers;

	public virtual bool DoDecision()
	{
		currentSwitchers = mySwitchers;
		int result;
		if (!RuntimeServices.EqualityOperator(currentSwitchers, null) && currentSwitchers.Length > 0)
		{
			float num = 0f;
			int num2 = 0;
			int num3 = 0;
			int num4 = 0;
			float[] array = null;
			for (num3 = 0; num3 < currentSwitchers.Length; num3++)
			{
				array = new float[currentSwitchers[num3].switcherPaths.Length];
				for (num4 = 0; num4 < currentSwitchers[num3].switcherPaths.Length; num4++)
				{
					currentSwitchers[num3].recalcSwitcherK(castle, (List<UnitCommon>)(object)enemyUnits, (List<UnitCommon>)(object)myUnits);
					num = currentSwitchers[num3].switcherPathsBotK[num4];
					array[num4] = num;
				}
				currentSwitchers[num3].convertToPrior(array);
			}
			result = 1;
		}
		else
		{
			result = 0;
		}
		return (byte)result != 0;
	}
}
