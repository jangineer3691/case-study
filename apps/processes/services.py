
from core.models import process

from .models import Process, PredefinedProcesses
from . import registry
import string
from pprint import pprint as pp

from apps.tasks.services import TaskService

class ProcessService:

    DEFAULT_NAME = "Data Mining"
    DEFAULT_PROCESS = 'crisp-dm'


    @staticmethod
    def initialize() -> Process:
        return ProcessService.default()

    @staticmethod
    def default() -> Process:
        return Process.objects.create(
            name=ProcessService.DEFAULT_NAME,
            definition=PredefinedProcesses(ProcessService.DEFAULT_PROCESS)
            )
    

    @staticmethod
    def specify(process_id:int) -> dict:
        
        try:
            p = Process.objects.get(id=process_id)
            slug = p.definition
            return registry.resolve(slug)
        except ValueError:
            raise ValueError(f"Process definition '{slug}' could not be resolved.")

    


    @staticmethod
    def define(process_id: int, definition:str) -> dict:
        """
        Get Specification of Predefined Process
        """
        try:
            p = Process.objects.get(id=process_id)
            p.definition = PredefinedProcesses(definition)
            p.kind = registry.resolve(p.definition).get("kind", "data")
            p.save()
            return ProcessService.specify(process_id)
        except ValueError:
            raise ValueError(f"Process definition '{definition}' is not valid.")

    @staticmethod
    def realize(process_id: int) -> list:
        """
        Realize the process specification into a list of Process phases.
        Returns a list of Process instances representing each phase.
        """
        try:
            p = Process.objects.get(id=process_id)
            specification = ProcessService.specify(process_id)
            return [ Process(
                name=phase.get("name", ""),
                description=phase.get("description", ""),
                number=phase.get("number", None),
                cycle=phase.get("cycle", False),
            ) for phase in specification.get("phases", [])]
        except ValueError:
            raise ValueError(f"Process specification could not be realized.")



    @staticmethod
    def build(process_id: int):
        """
        build the process with its predefined phases
        """
        try:
            process = Process.objects.get(id=process_id)
        except Process.DoesNotExist:
            raise ValueError(f"Process with id '{process_id}' does not exist.")
        
        if process.built:
            raise ValueError(f"Process '{process}' is already built.")

        
        if process.definition is None:
            raise ValueError(f"Process definition is not set for process '{process}'.")
        if process.definition not in PredefinedProcesses:
            raise ValueError(f"Process definition '{process.definition}' is not valid.")

        try:
            specification = ProcessService.specify(process_id)
            pp(specification)
            realization = ProcessService.realize(process_id)
            pp(realization)

            if specification.get("cycle", False):
                process.cycle = True
                process.save()

            for phase in realization:
                phase.process = process
                phase.save()
                

            for phase in process.phases.all().order_by('number'):
                next_phase = process.phases.filter(number=phase.number + 1).first()
                previous_phase = process.phases.filter(number=phase.number - 1).first()
                if previous_phase:
                    phase.predecessor = previous_phase
                if next_phase:
                    phase.successor = next_phase
                phase.save()

        except ValueError:
            raise ValueError(f"Process definition '{process.definition}' could not be resolved.")

    
    @staticmethod
    def activate(process_id: int):
        def _get_activities_for_phase(specification: dict, phase_number: int):
            return [phase["activities"] for phase in specification.get("phases", []) if phase.get("number") == phase_number][0]
        
        try:
            process = Process.objects.get(id=process_id)
        except Process.DoesNotExist:
            raise ValueError(f"Process with id '{process_id}' does not exist.")

        if not process.built:
            raise ValueError(f"Process '{process}' is not built.")
         
        specification = ProcessService.specify(process_id)
        for phase in process.phases.all().order_by('number'):
            activities = _get_activities_for_phase(specification, phase.number)
            pp(activities)
            for i, activity in enumerate(activities):
                task = TaskService.create_task(
                    name=activity.get("name"),
                    rank=i,
                    kind=activity.get("kind"),
                    process=phase
                )
