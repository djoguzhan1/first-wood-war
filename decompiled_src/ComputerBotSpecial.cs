using System;
using UnityEngine;

[Serializable]
public class ComputerBotSpecial : ComputerBot
{
	private float woodProc;

	private float magicProc;

	private bool autoWin;

	private bool castResources;

	private bool woodChecked;

	private bool timeElapsed;

	private float timeElapsedValue;

	public ComputerBotSpecial()
	{
		woodProc = 90f;
		magicProc = 85f;
	}

	public override void Start()
	{
		woodProc = 80f;
		magicProc = 85f;
		autoWin = false;
		castResources = false;
		if (NetworkSolutionView.skirmishMode)
		{
			woodProc = UnityEngine.Random.Range(0f, 70f);
			magicProc = UnityEngine.Random.Range(70f, 90f);
			autoWin = false;
			if (UnityEngine.Random.Range(0, 10) > 3)
			{
				autoWin = true;
			}
			if (UnityEngine.Random.Range(0, 10) > 3)
			{
				castResources = true;
			}
		}
	}

	public virtual bool DoDecision()
	{
		if (buildingMain.isSpecialMagicReady(1))
		{
			Players._players.castSpecialMagicRPCRaise(buildingMain, 1);
		}
		if (playerMainEnemy.linkerCastleIcon.procValue >= woodProc || castResources)
		{
			woodChecked = true;
		}
		if (buildingMain.isSpecialMagicReady(2) && woodChecked && playerMain.resources.wood < 100)
		{
			Players._players.castSpecialMagicRPCRaise(buildingMain, 2);
		}
		int result;
		if (buildingMain.isSpecialMagicReady(0) && !(playerMainEnemy.linkerCastleIcon.procValue < magicProc))
		{
			Players._players.castSpecialMagicRPCRaise(buildingMain, 0);
			result = 1;
		}
		else if (buildingMain.isSpecialMagicUsed(0) && buildingMain.isSpecialMagicUsed(1) && buildingMain.isSpecialMagicUsed(2) && autoWin)
		{
			if (!(playerMainEnemy.linkerCastleIcon.procValue < 90f))
			{
				if (!timeElapsed && timeElapsedValue == 0f)
				{
					timeElapsedValue = Time.time + 10f;
				}
				if (!(timeElapsedValue <= 0f) && !(Time.time <= timeElapsedValue))
				{
					timeElapsed = true;
				}
				if (timeElapsed)
				{
					App.win();
				}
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
